"""
Graph routes.

Each graph has three routes: the page, the image (PNG rendered in memory and
served without cache) and the data download (also generated in memory).
Nothing is written to disk.
"""

import io
from collections.abc import Mapping
from typing import Any, TypedDict

from flask import (
    Blueprint,
    Response,
    render_template,
    request,
    send_file,
    url_for,
)
from flask.typing import ResponseReturnValue
from flask_babel import gettext as _

from src.controllers.session_data import (
    csv_sample_thickness,
    graph_arguments,
    redirect_to_upload,
    uploaded_file_available,
)
from src.exceptions import InvalidParameterError
from src.models.dynamic_thickness_graph import DynamicThicknessGraph
from src.models.fixed_thickness_graph import FixedThicknessGraph
from src.models.graph import EXPORT_SCALE, IMAGE_SCALES, DownloadFile, Graph
from src.models.mu_epsilon_graph import MuEpsilonGraph
from src.models.variable_thickness_graph import VariableThicknessGraph
from src.utils.validation import (
    MAX_THICKNESS_MM,
    read_number,
    validate_range,
    validate_thickness,
    validate_variable_range,
)

graphs_bp = Blueprint("graphs", __name__, url_prefix="/graph")


class VariableRange(TypedDict):
    """Parameters of the variable-thickness graph, in mm."""

    start: float
    end: float
    step: float


@graphs_bp.before_request
def require_uploaded_file() -> ResponseReturnValue | None:
    """Every graph route depends on a file that was already uploaded."""
    if not uploaded_file_available():
        return redirect_to_upload()
    return None


def _read_scale(source: Mapping[str, Any]) -> float:
    """Scale requested in ``?scale=``; unknown values become 1."""
    try:
        scale = float(source.get("scale", 1))
    except (TypeError, ValueError):
        return 1.0
    return scale if scale in IMAGE_SCALES else 1.0


def _image_urls(endpoint: str, **parameters: Any) -> dict[str, str]:
    """
    Image URL and the ``srcset`` with the 1x and 1.5x versions, so the
    browser picks the resolution that suits the screen density, plus the
    URL that downloads the image as a file.
    """
    srcset = ", ".join(
        f"{url_for(endpoint, **parameters, scale=f'{scale:g}')} {scale:g}x"
        for scale in IMAGE_SCALES
    )
    return {
        "image_url": url_for(endpoint, **parameters),
        "image_srcset": srcset,
        "image_scales": ",".join(f"{scale:g}" for scale in IMAGE_SCALES),
        "image_download_url": url_for(endpoint, **parameters, download=1),
    }


def _png_response(graph: Graph) -> Response:
    """
    Response with the graph PNG at the requested scale, without cache. With
    ``?download=1`` the image comes at the export resolution, as a file.
    """
    if request.args.get("download") == "1":
        response = Response(
            graph.generate_png(EXPORT_SCALE), mimetype="image/png"
        )
        response.headers["Content-Disposition"] = (
            f'attachment; filename="{graph.image_file_name()}"'
        )
    else:
        response = Response(
            graph.generate_png(_read_scale(request.args)),
            mimetype="image/png",
        )
    # The same URL shows different graphs depending on the session's file
    response.headers["Cache-Control"] = "no-store"
    return response


def _download_response(file: DownloadFile) -> Response:
    """Response that makes the browser download the in-memory file."""
    return send_file(
        io.BytesIO(file.content),
        mimetype=file.mimetype,
        as_attachment=True,
        download_name=file.name,
    )


def _image_error(error: InvalidParameterError) -> Response:
    """Error for the <img>: returned as text (status 400), no redirect."""
    return Response(str(error), status=400, mimetype="text/plain")


# --- Permeability (mu) and permittivity (epsilon) ---------------------------


def _mu_epsilon_graph() -> MuEpsilonGraph:
    """Mu and epsilon graph of the session's file."""
    return MuEpsilonGraph(**graph_arguments())


@graphs_bp.route("/mu-epsilon")
def plot_mu_epsilon() -> ResponseReturnValue:
    """Page of the mu and epsilon graph."""
    return render_template(
        "mu_epsilon_graph.html",
        **_image_urls("graphs.mu_epsilon_image"),
    )


@graphs_bp.route("/mu-epsilon/image")
def mu_epsilon_image() -> ResponseReturnValue:
    """PNG of the mu and epsilon graph."""
    return _png_response(_mu_epsilon_graph())


@graphs_bp.route("/mu-epsilon/download")
def download_mu_epsilon() -> ResponseReturnValue:
    """Download of the mu and epsilon values measured by the VNA."""
    return _download_response(_mu_epsilon_graph().generate_download())


# --- Reflection Loss with fixed thickness -----------------------------------


def _fixed_thickness_graph() -> FixedThicknessGraph:
    """Graph with the file's thickness (refused if out of bounds)."""
    thickness = csv_sample_thickness()
    validate_thickness(thickness, _("Thickness in the file"))
    return FixedThicknessGraph(**graph_arguments(), thickness=thickness)


@graphs_bp.route("/rl-fixed-thickness")
def plot_rl_fixed_thickness() -> ResponseReturnValue:
    """Page of the RL graph with the thickness recorded in the file."""
    _fixed_thickness_graph()  # validates the thickness before the page
    return render_template(
        "fixed_thickness_graph.html",
        **_image_urls("graphs.rl_fixed_thickness_image"),
        thickness=csv_sample_thickness(),
    )


@graphs_bp.route("/rl-fixed-thickness/image")
def rl_fixed_thickness_image() -> ResponseReturnValue:
    """PNG of the RL graph with fixed thickness."""
    try:
        graph = _fixed_thickness_graph()
    except InvalidParameterError as error:
        return _image_error(error)
    return _png_response(graph)


@graphs_bp.route("/rl-fixed-thickness/download")
def download_rl_fixed_thickness() -> ResponseReturnValue:
    """Download of the RL curve with fixed thickness."""
    return _download_response(_fixed_thickness_graph().generate_download())


# --- Reflection Loss with variable thickness --------------------------------


def _read_variable_range(source: Mapping[str, Any]) -> VariableRange:
    """Reads and validates the start thickness, end thickness and step."""
    start = read_number(source, "start", _("Start thickness"))
    end = read_number(source, "end", _("End thickness"))
    step = read_number(source, "step", _("Step"))
    validate_variable_range(start, end, step)
    return {"start": start, "end": end, "step": step}


def _variable_thickness_graph(
    thickness_range: VariableRange,
) -> VariableThicknessGraph:
    """Variable-thickness graph of the session's file."""
    return VariableThicknessGraph(**graph_arguments(), **thickness_range)


@graphs_bp.route("/rl-variable-thickness")
def plot_rl_variable_thickness() -> ResponseReturnValue:
    """Page of the RL graph for a range of thicknesses."""
    thickness_range = _read_variable_range(request.args)
    graph = _variable_thickness_graph(thickness_range)
    parameters: dict[str, Any] = dict(thickness_range)
    return render_template(
        "variable_thickness_graph.html",
        **_image_urls("graphs.rl_variable_thickness_image", **parameters),
        lowest_rl_thickness=graph.lowest_rl_thickness(),
        **parameters,
    )


@graphs_bp.route("/rl-variable-thickness/image")
def rl_variable_thickness_image() -> ResponseReturnValue:
    """PNG of the RL graph for a range of thicknesses."""
    try:
        thickness_range = _read_variable_range(request.args)
    except InvalidParameterError as error:
        return _image_error(error)
    return _png_response(_variable_thickness_graph(thickness_range))


@graphs_bp.route("/rl-variable-thickness/download")
def download_rl_variable_thickness() -> ResponseReturnValue:
    """Download of the zip with the RL curves of the thickness range."""
    thickness_range = _read_variable_range(request.args)
    return _download_response(
        _variable_thickness_graph(thickness_range).generate_download()
    )


# --- Reflection Loss with dynamic thickness (slider) ------------------------


def _dynamic_thickness_graph(
    source: Mapping[str, Any],
) -> DynamicThicknessGraph:
    """Reads and validates the slider range and the chosen thickness."""
    min_label, max_label = _("Minimum thickness"), _("Maximum thickness")
    slider_min = read_number(source, "slider_min", min_label)
    slider_max = read_number(source, "slider_max", max_label)
    validate_range(slider_min, slider_max, min_label, max_label)
    # On the first display the slider starts at the minimum thickness
    thickness = read_number(
        source, "thickness", _("Thickness"), default=slider_min
    )
    thickness = min(max(thickness, slider_min), slider_max)
    return DynamicThicknessGraph(
        **graph_arguments(),
        thickness=thickness,
        slider_min=slider_min,
        slider_max=slider_max,
    )


@graphs_bp.route("/rl-dynamic-thickness")
def plot_rl_dynamic_thickness() -> ResponseReturnValue:
    """Page of the RL graph with the thickness chosen on a slider."""
    parameters: dict[str, Any] = dict(
        _dynamic_thickness_graph(request.args).slider_parameters()
    )
    return render_template(
        "dynamic_thickness_graph.html",
        **_image_urls("graphs.rl_dynamic_thickness_image", **parameters),
        max_thickness=f"{MAX_THICKNESS_MM:g}",
        **parameters,
    )


@graphs_bp.route("/rl-dynamic-thickness/image")
def rl_dynamic_thickness_image() -> ResponseReturnValue:
    """
    PNG of the dynamic graph. Also requested by the page's JavaScript when
    the slider moves, to swap the image without reloading.
    """
    try:
        graph = _dynamic_thickness_graph(request.args)
    except InvalidParameterError as error:
        return _image_error(error)
    return _png_response(graph)


@graphs_bp.route("/rl-dynamic-thickness/download")
def download_rl_dynamic_thickness() -> ResponseReturnValue:
    """Download of the RL curve for the thickness chosen on the slider."""
    thickness = read_number(request.args, "thickness", _("Thickness"))
    validate_thickness(thickness, _("Thickness"))
    graph = DynamicThicknessGraph(**graph_arguments(), thickness=thickness)
    return _download_response(graph.generate_download())

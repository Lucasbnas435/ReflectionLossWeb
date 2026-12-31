"""
Reflection Loss (RL) calculation and code shared by the RL graphs.

RL follows the transmission-line model for a single layer of material on a
metal plate; see ``ReflectionLossGraph._calculate_rl`` for the equation and
the sign convention.
"""

import math
from abc import ABC

import numpy as np
import numpy.typing as npt
from flask_babel import gettext as _
from matplotlib import colormaps
from matplotlib.figure import Figure

from src.models.graph import (
    FIGURE_SIZE,
    LINE_WIDTH,
    DownloadFile,
    Graph,
)
from src.utils.text_table import format_table
from src.utils.units import frequency_factor_hz

C = 2.998e8  # [m/s] speed of light in vacuum
Z0 = 50  # [ohm] reference impedance (cancels out in the RL calculation)
MAX_CURVES_INSIDE_LEGEND = 10

Matrix = npt.NDArray[np.float64]


class ReflectionLossGraph(Graph, ABC):
    """Base of the Reflection Loss graphs."""

    def _calculate_rl(
        self, data: Matrix, thickness: float
    ) -> tuple[Matrix, Matrix]:
        """
        Calculates the Reflection Loss for a sample thickness.

        Args:
            data: Matrix read by ``_read_txt_data``.
            thickness: Sample thickness in mm.

        Returns:
            Frequencies (in the VNA unit) and the matching RL (dB).
        """
        frequencies = data[:, 0]  # in the unit reported by the VNA
        frequencies_hz = frequencies * frequency_factor_hz(
            self._frequency_unit
        )

        # [m] Sample thickness (called L in the textbook)
        d = thickness * 1e-3

        # Relative permittivity and permeability (NRW)
        electric_permittivity = data[:, 1] + 1j * data[:, 2]
        magnetic_permeability = data[:, 3] + 1j * data[:, 4]

        # Single-layer model on a metal plate (short circuit):
        #   Zin = Z0 * sqrt(mu/eps) * tanh(j * 2*pi*f*d/c * sqrt(mu*eps))
        #   RL  = -20 * log10(|(Zin - Z0) / (Zin + Z0)|)
        #
        # Sign convention (kept on purpose): eps = e' + j*e'' and
        # mu = u' + j*u'', with e'' and u'' positive as exported by the VNA.
        # With this convention, |(Zin - Z0)/(Zin + Z0)| is exactly the
        # inverse of |Gamma| computed with the physical convention
        # eps = e' - j*e'' (which uses the complex conjugate). Therefore
        # -20*log10(...) = 20*log10(|Gamma|): RL comes out in negative dB
        # and the minimum of the curve marks the highest absorption.
        z = (
            Z0 * (magnetic_permeability / electric_permittivity) ** 0.5
        ) * np.tanh(
            1j
            * (2 * np.pi * d * frequencies_hz / C)
            * ((magnetic_permeability * electric_permittivity) ** 0.5)
        )
        rl = -20 * np.log10(np.abs((z - Z0) / (z + Z0)))  # [dB]
        return frequencies, rl

    def _create_curves_figure(
        self, data: Matrix, thicknesses: list[float]
    ) -> Figure:
        """Creates the figure with one RL curve per thickness."""
        many_curves = len(thicknesses) > MAX_CURVES_INSIDE_LEGEND
        fig = Figure(
            figsize=FIGURE_SIZE,
            layout="constrained" if many_curves else None,
        )
        ax = fig.subplots()

        # Up to 10 curves, Matplotlib's default colors; beyond that colors
        # would repeat, so a gradient is used (thinnest to thickest)
        colors = (
            colormaps["viridis"](np.linspace(0, 0.95, len(thicknesses)))
            if many_curves
            else [None] * len(thicknesses)
        )

        for thickness, color in zip(thicknesses, colors, strict=True):
            frequencies, rl = self._calculate_rl(data, thickness)
            ax.plot(
                frequencies,
                rl,
                label=str(thickness),
                color=color,
                linewidth=LINE_WIDTH,
            )

        if many_curves:
            # Legend in columns outside the plot area, so it is not cut off
            ax.legend(
                title=_("Thickness (mm)"),
                loc="upper left",
                bbox_to_anchor=(1.01, 1),
                ncol=math.ceil(len(thicknesses) / 17),
                fontsize="small",
            )
        else:
            ax.legend(title=_("Thickness (mm)"))
        ax.set_xlabel(self._frequency_label())
        ax.set_ylabel(_("Reflection Loss (dB)"))
        ax.set_title(self._file_title())
        return fig

    def _curve_text(self, frequencies: Matrix, rl: Matrix) -> str:
        """Content of the download .txt with one RL curve."""
        return format_table(
            [f"Frequency({self._frequency_unit})", "RL(dB)"],
            (
                [f"{frequency:.6f}", f"{rl_value:.6f}"]
                for frequency, rl_value in zip(frequencies, rl, strict=True)
            ),
        )

    def _single_thickness_png(self, thickness: float, scale: float) -> bytes:
        """PNG with the RL curve of a single thickness."""
        fig = self._create_curves_figure(self._read_txt_data(), [thickness])
        return self._figure_to_png(fig, scale)

    def _single_thickness_stem(self, thickness: float) -> str:
        """Download name (no extension) for a single thickness."""
        return f"{self._download_prefix()}_rl_{thickness:g}_mm"

    def _single_thickness_download(self, thickness: float) -> DownloadFile:
        """.txt file with the RL curve of a single thickness."""
        frequencies, rl = self._calculate_rl(self._read_txt_data(), thickness)
        return DownloadFile(
            content=self._curve_text(frequencies, rl).encode("utf-8"),
            name=f"{self._single_thickness_stem(thickness)}.txt",
        )

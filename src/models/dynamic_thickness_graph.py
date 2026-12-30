from src.models.graph import DownloadFile
from src.models.reflection_loss_graph import ReflectionLossGraph


class DynamicThicknessGraph(ReflectionLossGraph):
    """
    RL for a thickness chosen by the user on a slider, limited to the range
    between ``slider_min`` and ``slider_max``.
    """

    def __init__(
        self,
        csv_file_name: str,
        txt_path: str,
        frequency_unit: str,
        file_id: str,
        thickness: float = 1.0,
        slider_min: float = 1.0,
        slider_max: float = 10.0,
    ):
        """
        Args:
            csv_file_name: Name of the csv file uploaded by the user.
            txt_path: Path of the txt file to read.
            frequency_unit: Unit of the frequency.
            file_id: Unique id of the upload.
            thickness: Thickness chosen on the slider, in mm.
            slider_min: Minimum thickness of the slider, in mm.
            slider_max: Maximum thickness of the slider, in mm.
        """
        super().__init__(
            csv_file_name=csv_file_name,
            txt_path=txt_path,
            frequency_unit=frequency_unit,
            file_id=file_id,
        )
        self._thickness = thickness
        self._slider_min = slider_min
        self._slider_max = slider_max

    def slider_parameters(self) -> dict[str, float]:
        """Chosen thickness and slider range, to build the page."""
        return {
            "thickness": self._thickness,
            "slider_min": self._slider_min,
            "slider_max": self._slider_max,
        }

    def generate_png(self, scale: float = 1.0) -> bytes:
        return self._single_thickness_png(self._thickness, scale)

    def generate_download(self) -> DownloadFile:
        return self._single_thickness_download(self._thickness)

    def _download_stem(self) -> str:
        return self._single_thickness_stem(self._thickness)

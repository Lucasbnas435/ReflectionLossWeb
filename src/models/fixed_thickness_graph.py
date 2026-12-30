from src.models.graph import DownloadFile
from src.models.reflection_loss_graph import ReflectionLossGraph


class FixedThicknessGraph(ReflectionLossGraph):
    """RL for the sample thickness recorded in the VNA file."""

    def __init__(
        self,
        csv_file_name: str,
        txt_path: str,
        frequency_unit: str,
        file_id: str,
        thickness: float,
    ):
        """
        Args:
            csv_file_name: Name of the csv file uploaded by the user.
            txt_path: Path of the txt file to read.
            frequency_unit: Unit of the frequency.
            file_id: Unique id of the upload.
            thickness: Sample thickness in mm.
        """
        super().__init__(
            csv_file_name=csv_file_name,
            txt_path=txt_path,
            frequency_unit=frequency_unit,
            file_id=file_id,
        )
        self._thickness = thickness

    def generate_png(self, scale: float = 1.0) -> bytes:
        return self._single_thickness_png(self._thickness, scale)

    def generate_download(self) -> DownloadFile:
        return self._single_thickness_download(self._thickness)

    def _download_stem(self) -> str:
        return self._single_thickness_stem(self._thickness)

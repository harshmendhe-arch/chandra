import rasterio

class DFSARProcessor:

    def __init__(self, filepath):
        self.filepath = filepath

    def load_band(self):

        with rasterio.open(self.filepath) as src:

            band = src.read(1)

            profile = src.profile

        return band, profile
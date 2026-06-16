import json

def create_geojson_path(
    coordinates,
    output_file
):

    geojson = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {
                    "type": "LineString",
                    "coordinates": coordinates
                },
                "properties": {}
            }
        ]
    }

    with open(
        output_file,
        "w"
    ) as f:

        json.dump(
            geojson,
            f,
            indent=2
        )

    return output_file
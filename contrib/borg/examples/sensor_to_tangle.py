from botocore.vendored import get_client

def sensor_to_tangle(sensor_id):
    client = get_client('iot', config={'api_key': 'your_api_key'})
    try:
        client.put_sensor(
            name=sensor_id,
            description=sensor_id,
            value=sensor_id
        )
    except botocore.exceptions.ApiError as e:
        print(f"Error: {e}")

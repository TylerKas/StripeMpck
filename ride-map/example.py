from map_client import render_map

if __name__ == '__main__':
    payload = {'markers': [{'coordinate': [-122.4, 37.7], 'color': 'red'}]}
    print(render_map('http://127.0.0.1:8765', payload, 'output/example.png'))

from app1 import app


if __name__ == '__main__':
    print('\nCrop prediction web app: http://127.0.0.1:5000', flush=True)
    print('Press Ctrl+C to stop the server.', flush=True)
    app.run(host='127.0.0.1', port=5000, debug=False)

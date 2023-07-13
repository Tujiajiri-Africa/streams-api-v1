from flask import Flask, request, json

app = Flask(__name__)

@app.route('/')
def home():
    return 'Ok'

@app.route('/api/stream', methods=['GET', 'POST'])
def get_stream_data():
    streamId = request.args.get('id')
    if streamId is None:
        return {
            'status': False,
            'code': 404,
            'data': {
                'id' : None
            }
        }
    
    return {
        'status': True,
        'code': 200,
        'data' : {
            'id': streamId
        }

    }

@app.route('/api/streams/incoming', methods=['GET','POST'])
def get_incoming_streams():
    pass

@app.route('/api/streams/outgoing', methods=['GET','POST'])
def get_outgoing_streams():
    pass

@app.route('/api/streams/cancelled', methods=['GET','POST'])
def get_cancelled_streams():
    pass

@app.route('/api/streams/active', methods=['GET','POST'])
def get_active_streams():
    pass

@app.route('/api/streams/completed', methods=['GET','POST'])
def get_completed_streams():
    pass
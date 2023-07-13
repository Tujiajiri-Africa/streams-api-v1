from flask import Flask, request, json

app = Flask(__name__)

@app.route('/')
def home():
    return 'Ok'

@app.route('/api/stream/<int:id>', methods=['GET', 'POST'])
def get_stream_data(id):
    #streamId = request.args.get('id')
    if id is None:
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
            'id': id
        }

    }

@app.route('/api/streams/<user>/incoming', methods=['GET','POST'])
def get_incoming_streams(user):
    pass

@app.route('/api/streams/<user>/outgoing', methods=['GET','POST'])
def get_outgoing_streams(user):
    pass

@app.route('/api/streams/<user>/cancelled', methods=['GET','POST'])
def get_cancelled_streams(user):
    pass

@app.route('/api/streams/<user>/active', methods=['GET','POST'])
def get_active_streams(user):
    pass

@app.route('/api/streams/<user>/completed', methods=['GET','POST'])
def get_completed_streams(user):
    pass
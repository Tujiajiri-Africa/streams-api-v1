from main import app, handle_contract_events
from multiprocessing import Process, Value
#--preload gunicorn
if __name__ =='__main__':
    #p = Process(target=handle_contract_events)
    #p = Process(target=handle_contract_events, args=(recording_on,))
    #p.start()
    app.run(host='127.0.0.1', debug=True) #0.0.0.0 127.0.0.1
    #p.join()
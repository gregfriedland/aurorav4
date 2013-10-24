import time
import zmq
from AuroraViz.Config import SERVER_PORT, DEBUG_LEVEL, COMM_LISTEN_TIMEOUT_MS

class Comm(object):
    def __init__(self):
        self.context = zmq.Context()
        self.socket = self.context.socket(zmq.PAIR)
        self.socket.bind("tcp://*:" + str(SERVER_PORT)) # try IPC

        self.poller = zmq.Poller()
        self.poller.register(self.socket, zmq.POLLIN)
        print "Started ZMQ connection to AuroraServer on port " + str(SERVER_PORT)
        time.sleep(0.2)
    
        #print "Waiting for AuroraServer to start..."
        #msg = self.socket.recv()
        #print "AuroraViz received msg from AuroraServer: " + msg


    def send(self, msg):
        try:
            self.socket.send(msg, zmq.NOBLOCK)
        except zmq.ZMQError, e:
            print "Unable to send msg '%s' due to error: %s" % (msg, e)
            

    # listen for new incoming commands
    def listen(self, processMsg):
        socks = dict(self.poller.poll(COMM_LISTEN_TIMEOUT_MS))
    
        if self.socket in socks and socks[self.socket] == zmq.POLLIN:
            message = self.socket.recv()
            if DEBUG_LEVEL >= 2:
                print "AuroraViz received msg from AuroraServer: " + message
            if processMsg: processMsg(message)
            return True
        return False



# contains the main entry point with python code for running and managing the visualizations
# and sending them to the microcontroller

import zerorpc
import sys

class CommandRPC(object):
  def server_to_viz(self, cmd_str):
    return "AuroraViz received cmd from AuroraServer: %s" % (cmd_str)

rpcServer = zerorpc.Server(CommandRPC())
rpcServer.bind("tcp://0.0.0.0:4242")
rpcServer.run()

rpcClient = zerorpc.Client()
rpcClient.connect("tcp://127.0.0.1:4243")

# wait on input to stdin in the form of lines and send to the web server
for line in sys.stdin:
  output = rpcClient.viz_to_server(line)
  print "Sending cmd from AuroraViz to AuroraServer: " + line + ": " + str(output)


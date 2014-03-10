from serial.tools import list_ports
import serial, time
import numpy as np

end = 255

if __name__ == "__main__":
    portname = [port[0] for port in list_ports.comports()][-1]
    print "Connecting to " + portname
    port = serial.Serial(portname, baudrate=9600, timeout=0, writeTimeout=0)
    
    while True:
        x = np.random.randint(0,256,1599)
        x[x==end] = end-1
        x = [end] + list(x)
        print x[:10]
        xstr = "".join(map(chr,x))
        port.write(xstr)

        time.sleep(0.1)
        print port.readline()

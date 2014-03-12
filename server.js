var sys = require('sys');
var url = require('url');
var http = require('http');
var fs = require('fs');
var express = require('express');
var md5 = require('MD5');
var zmq = require('zmq');

var socket = zmq.socket('pair')
socket.connect('tcp://localhost:4243');
console.log('ZMQ server started on port 4243');

var jobCount = 1;
var jobs = {};

socket.on('message', function(data) {
  data = JSON.parse(data);
  var id = data.id;
  console.log("Received message from AuroraViz: " + JSON.stringify(data));
  if (id && jobs[id]) {
    jobs[id](data);
    
    delete jobs[id];
  }
});

var app = express();
//app.use(express.logger());
app.use(express.cookieParser() );
app.use(express.session({ secret: 'porter' }));
app.use(express.static(__dirname + "/public"));
app.engine('html', require('ejs').renderFile);
app.set('views', __dirname + '/public');
app.use(express.bodyParser());

app.get('/', function(req, res) {
  res.render('aurora.html');
});


function sendToViz(clientData, res) {
  clientData.id = jobCount;
  clientData = JSON.stringify(clientData);
  console.log("Sending msg to AuroraViz: " + clientData);
  
  jobs[jobCount] = function(vizData) {
    console.log("Sending message to AuroraClient: " + JSON.stringify(vizData));
    res.contentType('application/json');
    res.send(vizData);
  }
  ++jobCount;
  
  socket.send(clientData);
}

app.post('/sendCmd', function(req, res) {
  sendToViz(req.body, res);
});

app.get('/getCmd', function(req, res) {
  sendToViz(url.parse(req.url, true).query, res);
});

app.get('/image', function(req, res) {
  fs.readFile("public/image.png", function(err, original_data){
    if (err) {
      console.log("Error loading image file: " + err);
      res.send("");
      return;
    } else if (original_data.length == 0) {
      console.log("Error loading image file: has no data");
      res.send("");
      return;
    }
    
    var base64Image = original_data.toString('base64');
    var image = "data:image/png;base64," + base64Image;
    res.send(image);
  });
});


port = 80;
console.log('Trying to start express on port ' + port);
server = app.listen(port);
server.on('error', function(err) {
  port = 8080;
  console.log('Trying to start express on port ' + port);
  server = app.listen(port);
});

process.on('SIGINT', function() {
  server.close();
  process.exit();
});


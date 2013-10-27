var sys = require('sys');
var url = require('url');
var http = require('http');
var fs = require('fs');
var express = require('express');
var md5 = require('MD5');
var zmq = require('zmq');

var msg = {};
var socket = zmq.socket('pair')
socket.on('message', function(data) {
  console.log("Received msg from AuroraViz:" + data.toString());
  data = JSON.parse(data);
  msg[data.sessionID + "_" + data.cmd] = data;
});
socket.connect('tcp://localhost:4242');
console.log('ZMQ server started on port 4242');

function sendMsg(req, res) {
  var data = url.parse(req.url, true).query;
  var key = req.sessionID + "_" + data.cmd;
  //console.log("Using key: " + key + " for msg: " + JSON.stringify(data));
  
  if (msg[key] != null) {
    res.contentType('application/json');
    res.send(msg[key]);
    console.log("Sending message to AuroraClient: " + JSON.stringify(msg[key]));
    delete msg[key];
  } else {
    setTimeout(function() { sendMsg(req, res); }, 100);
  }
}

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

app.post('/sendCmd', function(req, res) {
  var data = req.body;
  data.sessionID = req.sessionID;
  var data = JSON.stringify(data);
  console.log("Sending msg to AuroraViz: " + data);
  socket.send(data);

  res.contentType('application/json');
  res.send({data: "Success"});
});

app.get('/getCmd', function(req, res) {
  var data = url.parse(req.url, true).query;
  data.sessionID = req.sessionID;
  var data = JSON.stringify(data);
  
  var key = req.sessionID + "_" + data.cmd;
  msg[key] = null;
  console.log("Received request from AuroraClient:" + data);
  socket.send(data);
  setTimeout(function() { sendMsg(req, res); }, 100);
});

app.get('/image', function(req, res) {
  fs.readFile("public/image.png", function(err, original_data){
    if (err) {
      console.log("Error loading image file: " + err);
      res.send("");
      return;
    } else if (original_data.length == 0) {
      //console.log("Error loading iamge file: has no data");
      res.send("");
      return;
    }
    
    var base64Image = original_data.toString('base64');
    var image = "data:image/png;base64," + base64Image;
    res.send(image);
  });
});
         

server = app.listen(8080);
console.log('Express started on port 8080');

process.on('SIGINT', function() {
  server.close();
  process.exit();
});


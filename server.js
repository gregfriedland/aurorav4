var sys = require('sys');
var http = require('http');
var fs = require('fs');
var express = require('express');
var md5 = require('MD5');
var zmq = require('zmq');


var settings;
var socket = zmq.socket('pair')
socket.on('message', function(msg) {
  console.log("Received msg from AuroraViz:" + msg.toString());
  var data = JSON.parse(msg);
  if (data.msg == "set_settings") {
    settings = data;
  } else {
    console.log("  Ignoring");
  }
});
socket.connect('tcp://localhost:4242');
console.log('ZMQ server started on port 4242');
socket.send('randomize_params');

function sendSettings(req, res) {
  if (settings != null) {
    res.contentType('application/json');
    res.send(settings);
  } else {
    setTimeout(function() { sendSettings(req, res); }, 100);
  }
}

var app = express();
//app.use(express.logger());
app.use(express.static(__dirname + "/public"));
app.engine('html', require('ejs').renderFile);
app.set('views', __dirname + '/public');
app.use(express.bodyParser());


app.get('/', function(req, res) {
  res.render('aurora.html', {title: 'test render title'})
});

app.post('/cmd', function(req, res) {
  var cmd_str = req.body.request;
  console.log("AuroraServer received msg from AuroraClient: " + cmd_str);
  console.log("Sending msg from AuroraServer to AuroraViz: " + cmd_str);
  socket.send(cmd_str);

  res.contentType('application/json');
  res.send({data: "Success"});
});

app.get('/getSettings', function(req, res) {
  console.log("AuroraServer received request to get settings from AuroraClient");
  settings = null;
  socket.send("get_settings");
  setTimeout(function() { sendSettings(req, res); }, 100);
  console.log("Waiting for AuroraViz to send settings: " + res);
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


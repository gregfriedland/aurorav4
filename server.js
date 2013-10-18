var sys = require('sys');
var http = require('http');
var fs = require('fs');
var express = require('express');
var md5 = require('MD5');
var zerorpc = require("zerorpc");

var rpcClient = new zerorpc.Client();
rpcClient.connect("tcp://127.0.0.1:4242");

var rpcServer = new zerorpc.Server({
  viz_to_server: function(cmd) {
    console.log("AuroraServer received cmd from AuroraViz: " + cmd);
    //reply(cmd);
  }
});
rpcServer.bind("tcp://0.0.0.0:4243");
rpcServer.on("error", function(error) {
  console.error("RPC server error:", error);
});
console.log('RPC server started on port 4243');


var app = express();
//app.use(express.logger());
app.use(express.static(__dirname + "/public"));
app.engine('html', require('ejs').renderFile);
app.set('views', __dirname + '/public');
app.use(express.bodyParser());


app.get('/', function(req, res) {
  res.render('aurora.html', {title: 'test render title'})
});

app.post('/set', function(req, res) {
  var request = req.body.request;
  console.log("AuroraServer received request from AuroraClient: " + request);

  // send the request to python
  rpcClient.invoke("server_to_viz", request, function(error, res, more) {
    console.log("Sending cmd from AuroraServer to AuroraViz: " + request + "; result: " + res);
  });
  
  res.contentType('application/json');
  res.send({data: "Success"});
});

app.listen(8080);
console.log('Express started on port 8080');


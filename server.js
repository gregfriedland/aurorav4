var sys = require('sys');
var http = require('http');
var fs = require('fs');
var express = require('express');
var md5 = require('MD5');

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
  console.log("Received request: " + request);
  // send the request to python
  
  res.contentType('application/json');
  res.send({data: "Request received"});
});

app.listen(8080);
console.log('Express started on port 8080');


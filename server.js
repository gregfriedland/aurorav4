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

app.post('/setProgram', function(req, res) {
  var program = req.body.program;
  console.log("Received request to set program to " + program);
  // send the program setting to python
});


app.listen(8080);
console.log('Express started on port 8080');


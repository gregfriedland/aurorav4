var sys = require('sys');
var http = require('http');
var fs = require('fs');
var spawn = require('child_process').spawn;
var exec = require('child_process').exec;
var express = require('express');
var md5 = require('MD5');

var stdout = ""; // stdout buffer
var stderr = ""; // stderr buffer
var child_process = null; // the running process
var sessionID = null; // the currently active session id (only 1 allowed at a time)
var imageName = "image.png";

var createSessionID = function(req) {
    return md5(req.socket.remoteAddress + "" + Date.now());
}

function create_file(code, filename)
{
    fs.writeFile(filename, code, function(err) {
	if(err) {
            console.log(err);
	} else {
            console.log("The file was saved!");
	}
    }); 
}

function embed_code(template_file, code_body, width, height, fps, callback) 
{
    return fs.readFile(template_file, 'utf8', function (err,data) {
	if (err) {
	    console.log("Error loading processing template file:" + err);
	}
	
	var code = data;
	code = code.replace(/%code%/g, code_body);
	code = code.replace(/%width%/g, width);
	code = code.replace(/%height%/g, height);
	code = code.replace(/%fps%/g, fps);

	callback(code);
    });
}

function kill(child_process)
{
    // child_process.kill() does not appear to have any effect
    exec("pkill -P " + child_process.pid + "; kill " + child_process.pid, function (error, stdout, stderr) {
	if (stdout != "") sys.print('kill stdout: ' + stdout);
	if (stderr != "") sys.print('kill stderr: ' + stderr);
	if (error !== null) {
	    console.log('kill error: ' + error);
	}
    });
}

function run_code(cmd, code, filename) 
{
    if (child_process != null) {
	//process.disconnect(child_process);
	console.log("Killing spawned process " + child_process.pid);
	kill(child_process);
	
	stdout = "";
	stderr = "";
    }

    create_file(code, filename);
    child_process = spawn(cmd, [__dirname +"/" + filename]);
    console.log("Starting spawned process");

    child_process.stdout.on('data', function (data) {
	var str = data.toString();
	//console.log('stdout: ' + data.toString().trim());

	var regex = new RegExp(/.*%image%=(\w+\.png).*/);
	var matches = str.match(regex);
	if (matches != null) {
	    imageName = matches[1];
	    str = str.replace(/%image%=\w+\.png/g, "");
	}

	str = str.trim();
	stdout += str;
    });

    child_process.stderr.on('data', function (data) {
	console.log('stderr: ' + data.toString().trim());
	stderr += data.toString();
    });

//    child_process.on('close', function (code) {
//	console.log('child process closed with code ' + code);
//    });

    child_process.on('exit', function (code) {
	console.log('child process ' + child_process.pid + ' exited with code ' + code);
    });
}


var app = express();
//app.use(express.logger());
app.use(express.static(__dirname + "/public"));
app.engine('html', require('ejs').renderFile);
app.set('views', __dirname + '/public');
app.use(express.bodyParser());

app.get('/', function(req, res) {
    res.render('run.html', {title: 'res vs app render'})
});

app.post('/codeSubmit', function(req, res) {
    sessionID = createSessionID(req);

    console.log("Received " + req.body.language + " code");
    if (req.body.language == "Python") {
	res.contentType('application/json');
	code = embed_code("Aurora-template.py", req.body.code, 
			  32, 17, 5, 
			  function(code) {
			      run_code("python", code, "run.py"); 
			  });
	res.send({"sessionID": sessionID});
    } else if (req.body.language == "Processing") {
	res.contentType('application/json');
	code = embed_code("Aurora-template.java", req.body.code, 
			  32, 17, 30, 
			  function(code) {
			      run_code("./processing/compile_and_run.sh", code, "Aurora.java"); 
			  });
	res.send({"sessionID": sessionID});
    } else {
	res.send({"msg": "Unknown language"});
    }
});

app.post('/runUpdate', function(req, res) {
    //console.log("sessionID=" + sessionID);
    var data = {"stdout": "", "stderr": ""};
    if (req.body.sessionID == sessionID) {
	data = {"stdout": stdout, "stderr": stderr, "imageName": imageName};
	stdout = "";
	stderr = "";
    }
    
    res.contentType('application/json');
    res.send(data);
});


app.listen(8080);
console.log('Express started on port 8080');


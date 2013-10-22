$(document).ready(function() {
  console.log('init');

  
  function updateImage() {
    var src = "/public/image.png?random="+new Date().getTime();
    $("#screenShot").attr("src", src)  
    $("#screenShot").fadeOut(function(){
       $("#screenShot").fadeIn();
    });
    
    setTimeout(updateImage, 250);     
  }
  
  $('#bzr_btn').click(function(event) {
    event.preventDefault();
    $.ajax({ type: "POST", url: "/cmd", data: { request: "set_program bzr" } });
  });
  
  $('#alienblob_btn').click(function(event) {
    event.preventDefault();
    $.ajax({ type: "POST", url: "/cmd", data: { request: "set_program alienblob" } })
      .done(function( msg ) { //alert( "Request received: " + msg.data );
    });
  });

  $('#randomize_params_btn').click(function(event) {
    event.preventDefault();
    $.ajax({ type: "POST", url: "/cmd", data: { request: "randomizeParams" } });
  });

  if (window.DeviceMotionEvent) {
    window.addEventListener('devicemotion', deviceMotionHandler, false);
  } else {
    console.log("Device motion not supported on this device.");
  }

  var lastAccelX=0, lastAccelY=0, lastAccelZ=0;
  function deviceMotionHandler(eventData) {
    // Grab the acceleration from the results
    var accel = eventData.acceleration;
    if (Math.abs(accel.x - lastAccelX) > 0.1 || Math.abs(accel.y - lastAccelY) > 0.1 || Math.abs(accel.z - lastAccelZ) > 0.1) {
        var msg = "set_accel " + accel.x.toFixed(2) + " " + accel.y.toFixed(2) + " " + accel.z.toFixed(2);
        $.ajax({ type: "POST", url: "/cmd", data: { request: msg } });
    
        lastAccelX = accel.x;
        lastAccelY = accel.y;
        lastAccelZ = accel.z;
      }
    
    // Grab the rotation rate from the results
    var rotation = eventData.rotationRate;
    
    // Grab the refresh interval from the results
    var info = eventData.interval;
  }
  
  updateImage();
});
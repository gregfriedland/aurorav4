$(document).ready(function() {
  console.log('init');

  /////////////// AJAX loop calls //////////////////
  function updateImage() {
    $.ajax({
      type: "GET",
      url:'/image?random='+new Date().getTime(),
      contentType: "image/png",
      timeout: 100,
      success: function(data) {
        if (data.length != 0) {
          $('#screenShot').attr("src", data);
          //console.log("Got image: " + data);
        }
      }});
    setTimeout(updateImage, 100);
  }

  function updateSettings() {
    $.ajax({
    type: "GET",
    url:'/getSettings?random='+new Date().getTime(),
    timeout: 500,
    success: function(data) {
      // we need to unbind the slider events before we change the values
      // otherwise setting the values here will trigger sending of settings to the server
      unbindSliderEvents();

      $('#speedslider').val(data.speed*100).slider('refresh');
      $('#customslider').val(data.custom*100).slider('refresh');
      $('#zoomslider').val(data.zoom*100).slider('refresh');
      $('#colorslider').val(data.colorCycling*100).slider('refresh');
      $('#paletteslider').val(data.palette).slider('refresh');
      
      // then rebind
      bindSliderEvents();
    }});
    setTimeout(updateSettings, 1000);
  }
  
  updateImage();
  updateSettings();
  
  
  /////////////// UI handling //////////////////
  $('#bzr_btn').click(function(event) {
    event.preventDefault();
    $.ajax({ type: "POST", url: "/cmd", data: { request: "set_program Bzr" } });
  });
  
  $('#alienblob_btn').click(function(event) {
    event.preventDefault();
    $.ajax({ type: "POST", url: "/cmd", data: { request: "set_program AlienBlob" } })
      .done(function( msg ) { //alert( "Request received: " + msg.data );
    });
  });

  $('#randomize_params_btn').click(function(event) {
    event.preventDefault();
    $.ajax({ type: "POST", url: "/cmd", data: { request: "randomize_params" } });
  });

  function bindSliderEvents() {
    $('#speedslider').bind("change", function(event, ui) {
      var val = $('#speedslider').slider().val() / 100.0;
      $.ajax({ type: "POST", url: "/cmd", data: { request: "set_speed " + val } });
    });
    
    $('#colorslider').bind("change", function(event, ui) {
      var val = $('#colorslider').slider().val() / 100.0;
      $.ajax({ type: "POST", url: "/cmd", data: { request: "set_colorcycling " + val } });
    });
    
    $('#zoomslider').bind("change", function(event, ui) {
      var val = $('#zoomslider').slider().val() / 100.0;
      $.ajax({ type: "POST", url: "/cmd", data: { request: "set_zoom " + val } });
    });
    
    $('#customslider').bind("change", function(event, ui) {
      var val = $('#customslider').slider().val() / 100.0;
      $.ajax({ type: "POST", url: "/cmd", data: { request: "set_custom " + val } });
    });
    
    $('#paletteslider').on('slidestop', function( event ) {
      var val = $('#paletteslider').slider().val();
      $.ajax({ type: "POST", url: "/cmd", data: { request: "set_palette " + val } });
    });
  }
  
  function unbindSliderEvents() {
    $('#speedslider').unbind("change");
    $('#colorslider').unbind("change");
    $('#zoomslider').unbind("change");
    $('#customslider').unbind("change");
    $('#paletteslider').unbind("slidestop");
  }

  bindSliderEvents();


  /////////////// Accelerometer handling //////////////////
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
  
});
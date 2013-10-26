$(document).ready(function() {
  var programs = [];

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

  function getSettings() {
    $.ajax({
    type: "GET",
    url:'/getSettings?random='+new Date().getTime(),
    timeout: 500,
    success: function(data) {
      // we need to unbind the slider events before we change the values
      // otherwise setting the values here will trigger sending of settings to the server
      unbindSliderEvents();

      if (data.programs != programs) {
        // the availabe programs have changed so update the buttons
        programs = data.programs;
        var html = "";
        for (var i=0; i<programs.length; ++i) {
          html = html + '<div class="ui-block-a"><button id="' + programs[i] + '" type="submit" data-theme="a">' + programs[i] + '</button></div>';
        }
        $("#programs").html(html);
        $("#programs").trigger("create");
        
        // and update the click bindings
        for (var i=0; i<programs.length; ++i) {
          $('#'+programs[i]).on('click', {prog:programs[i]}, function(event) {
            event.preventDefault();
            $.ajax({ type: "POST", url: "/cmd", data: { request: "{'cmd':'set_program', 'arg':'"+event.data.prog+"'}" } });
          });
        }
      }

      $('#speedslider').val(data.speed*100).slider('refresh');
      $('#customslider').val(data.custom*100).slider('refresh');
      $('#zoomslider').val(data.zoom*100).slider('refresh');
      $('#colorslider').val(data.colorCycling*100).slider('refresh');
      $('#paletteslider').val(data.palette).slider('refresh');
      
      // then rebind
      bindSliderEvents();
    }});
    setTimeout(getSettings, 1000);
  }
  
  updateImage();
  getSettings();
  
  
  /////////////// UI handling //////////////////
  function sendSettings() {
    var speed = $('#speedslider').slider().val() / 100.0;
    var colorCycling = $('#colorslider').slider().val() / 100.0;
    var zoom = $('#zoomslider').slider().val() / 100.0;
    var custom = $('#customslider').slider().val() / 100.0;
    var palette = $('#paletteslider').slider().val();
    var settings = {cmd:"set_settings", speed:speed, colorCycling:colorCycling, zoom:zoom, custom:custom, palette:palette};
    $.ajax({ type: "POST", url: "/cmd", data: { request: JSON.stringify(settings) } });
  }
  
//  $('#bzr_btn').click(function(event) {
//    event.preventDefault();
//    $.ajax({ type: "POST", url: "/cmd", data: { request: "{'cmd':'set_program', 'arg':'Bzr'}" } });
//  });
//  
//  $('#alienblob_btn').click(function(event) {
//    event.preventDefault();
//    $.ajax({ type: "POST", url: "/cmd", data: { request: "{'cmd':'set_program', 'arg':'AlienBlob'}" } })
//      .done(function( msg ) { //alert( "Request received: " + msg.data );
//    });
//  });

  $('#randomize_params_btn').click(function(event) {
    event.preventDefault();
    $.ajax({ type: "POST", url: "/cmd", data: { request: "{'cmd':'randomize_settings'}" } });
  });

  function bindSliderEvents() {
    $('#speedslider').bind("change", function(event, ui) { sendSettings() });
    $('#colorslider').bind("change", function(event, ui) { sendSettings() });
    $('#zoomslider').bind("change", function(event, ui) { sendSettings() });
    $('#customslider').bind("change", function(event, ui) { sendSettings() });
    $('#paletteslider').bind("slidestop", function(event, ui) { sendSettings() });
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
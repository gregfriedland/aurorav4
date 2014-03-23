$(document).ready(function() {
  var currSettings;
  console.log('init');

  /////////////// Recurring call to update the image showing the display //////////////////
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
    setTimeout(updateImage, 500);
  }


  /////////////// Get the program options and create the UI //////////////////
  function createUI() {
    $.ajax({
    type: "GET",
    url:'/getCmd?random='+new Date().getTime(),
    timeout: 1000,
    data: {cmd:"get_programs"},
    success: function(data) {
      //console.log("Received from get_programs request: " + JSON.stringify(data));
      createProgramsUI(data.programs);
      currSettings = Object.keys(data.settings);
      createSettingsUI(data.settingsRanges);
      updateSettings(data.settings);
    },
    error: function(data) { console.log("Error while receiving get_programs: " + JSON.stringify(data)); }
    });
  }
  

  /////////////// Create the UI of the programs buttons //////////////////
  function createProgramsUI(newPrograms) {
    programs = newPrograms;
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
        $.ajax({ type: "POST",
                 url: "/sendCmd",
                 data: {cmd:"set_program", arg:event.data.prog},
                 success: function(data) {
                   createUI();
                   updateSettings(data.settings);
                 }
        });
      });
    }
  }
  
  
  /////////////// Create the UI of the settings sliders //////////////////
  function createSettingsUI(settingsRanges) {
    //var html = "<li data-role='fieldcontain'><button type='submit' id='randomize_settings_btn' data-theme='a'>Pick settings for me!</button></li>";
    var html = "<div class='ui-block-a'><button type='submit' id='randomize_settings_btn' data-theme='a'>Pick settings for me!</button></div>";

    //console.log("Settings ranges: " + Object.keys(settingsRanges));
    var settings = Object.keys(settingsRanges);
    for (var i=0; i<settings.length; ++i) {
      var setting = settings[i];
      //console.log("Settings range for " + setting + ": " + settingsRanges[setting]);
      var min = settingsRanges[setting][0];
      var max = settingsRanges[setting][1];

      // works mostly with ui-grid-solo but doesn't respond well when switching from portrait to landscape and back on iphone
      //html += "<div data-role='fieldcontain'><label for='"+setting+"slider'>"+setting+"</label>";
      //html += "<input type='range' name='"+setting+"slider' id='"+setting+"slider' value='"+min+"' min='"+min+"' max='"+max+"' data-highlight='true'></div>";

      html += "<div data-role='fieldcontain'><label for='"+setting+"slider'>"+setting+"</label>";
      html += "<input type='range' name='"+setting+"slider' id='"+setting+"slider' value='"+min+"' min='"+min+"' max='"+max+"' data-highlight='true'></div>";
    }
    $("#settings").html(html);
    $("#settings").trigger("create");
    
    bindSettingsEvents();
  }

  function updateSettings(newSettings) {
    // we need to unbind the slider events before we change the values
    // otherwise setting the values here will trigger sending of settings to the server
    unbindSettingsEvents();
    
    for (var i=0; i<currSettings.length; ++i) {
      var setting = currSettings[i];
      //console.log("Updating setting: " + setting + "; " + newSettings[setting]);
      if (setting && newSettings[setting]) {
        $('#'+setting+'slider').val(newSettings[setting]).slider('refresh');
      }
    }
    
    // then rebind
    bindSettingsEvents();
  }
  
  /////////////// Recurring call to retrieve the settings //////////////////
  // This is necessary if the settings change on the backend without a request from the client
  // FIX: we don't need to unbind unless the values change
  function getSettings() {
    $.ajax({
          type: "GET",
          url:'/getCmd?random='+new Date().getTime(),
          timeout: 500,
          data: {cmd:"get_settings"},
          success: function(data) { updateSettings(data.settings); }
    })
    setTimeout(getSettings, 1000);
  }
  
  
  /////////////// Send updated settings back to AuroraViz //////////////////
  function sendSettings() {
    var data = {cmd:"set_settings", settings:{}};
    for (var i=0; i<currSettings.length; ++i) {
      var setting = currSettings[i];
      data.settings[setting] = $('#'+setting+'slider').slider().val();
    }
    //console.log("Sending settings: " + JSON.stringify(data));
    $.ajax({ type: "POST",
             url: "/sendCmd",
             data: data,
             timeout: 200,
             success: function(data) { },// console.log("Response from set_settings: " + JSON.stringify(data));},
             //complete: function(data) { console.log("Response from set_settings2: " + JSON.stringify(data));},
             error: function(data) { console.log("Error while receiving set_settings: " + JSON.stringify(data)); }
             });
  }


  /////////////// Bind and unbind the settings sliders //////////////////
  function bindSettingsEvents() {
    for (var i=0; i<currSettings.length; ++i) {
      var setting = currSettings[i];
      $('#'+setting+'slider').bind("change", function(event, ui) { sendSettings() });
    }
    $('#randomize_settings_btn').click(function(event) {
      event.preventDefault();
      $.ajax({ type: "POST",
               url: "/sendCmd",
               data: {cmd:"randomize_settings"},
               success: function(data) { updateSettings(data.settings); }
      });
    });
  }
                                       
  function unbindSettingsEvents() {
    for (var i=0; i<currSettings.length; ++i) {
      var setting = currSettings[i];
      $('#'+setting+'slider').unbind();
    }
    $('#randomize_settings_btn').unbind();
  }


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


  /////////////// Start things off //////////////////
  createUI();
  getSettings();
  //updateImage();
});

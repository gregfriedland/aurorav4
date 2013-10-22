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
  
  updateImage();
});
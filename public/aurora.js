$(document).ready(function() {
  console.log('init');

  $('#bzr_btn').click(function(event) {
    event.preventDefault();
    $.ajax({ type: "POST", url: "/set", data: { request: "program=bzr" } });
  });
  
  $('#alienblob_btn').click(function(event) {
    event.preventDefault();
    $.ajax({ type: "POST", url: "/set", data: { request: "program=alienblob" } })
      .done(function( msg ) { //alert( "Request received: " + msg.data );
    });
  });

  $('#randomize_params_btn').click(function(event) {
    event.preventDefault();
    $.ajax({ type: "POST", url: "/set", data: { request: "randomizeParams" } });
  });
});
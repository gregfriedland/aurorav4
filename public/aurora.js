$(document).ready(function() {// or $(function()
  console.log('init');
  //$('.api-div').hide();
  //$('.api-div#api-intro').show();

  $('#bzr_btn').click(function(event) {
    event.preventDefault();
    
    // pop up a test dialog
//    $(document).simpledialog2({
//      mode: 'blank',
//      headerText: 'Some Stuff',
//      headerClose: true,
//      blankContent : "<div>BZR clicked</div>" + //"<ul data-role='listview'><li>Some</li><li>List</li><li>Items</li></ul>"+
//      "<br><a rel='close' data-role='button' href='#'>Close</a>"
//    });
    
    // send request to server
    $.ajax({ type: "POST", url: "/set", data: { request: "program=bzr" } }) });
  });
  
  $('#alienblob_btn').click(function(event) {
    event.preventDefault();
    $.ajax({ type: "POST", url: "/set", data: { request: "program=alienblob" } })
      .done(function( msg ) { //alert( "Request received: " + msg.data );
    });
  });

  $('#randomize_params_btn').click(function(event) {
    event.preventDefault();
    $.ajax({ type: "POST", url: "/set", data: { request: "randomizeParams" } }) });
  });
});
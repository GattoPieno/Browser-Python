// Proxy Authentication Handler
// This extension automatically provides credentials for proxy authentication

let proxyCredentials = {
  username: '',
  password: ''
};

// Listen for auth required events
chrome.webRequest.onAuthRequired.addListener(
  (details, callback) => {
    console.log('Proxy authentication required for:', details.url);
    
    // If we have credentials, provide them
    if (proxyCredentials.username && proxyCredentials.password) {
      console.log('Providing proxy credentials for user:', proxyCredentials.username);
      callback({
        authCredentials: {
          username: proxyCredentials.username,
          password: proxyCredentials.password
        }
      });
    } else {
      console.warn('No proxy credentials configured');
      callback({cancel: false});
    }
  },
  {urls: ["<all_urls>"]},
  ['asyncBlocking']
);

// Listen for messages to update credentials
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.type === 'setProxyCredentials') {
    proxyCredentials.username = request.username || '';
    proxyCredentials.password = request.password || '';
    console.log('Proxy credentials updated for user:', proxyCredentials.username);
    sendResponse({success: true});
  }
  return true;
});

console.log('Proxy Authentication Extension loaded');

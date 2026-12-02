/* AionUi Home Assistant add-on — ingress URL shim.
 *
 * Home Assistant serves this add-on under /api/hassio_ingress/<token>/ and
 * strips that prefix before proxying the request, but the AionUi web client
 * issues absolute /api/... , /login and /ws requests. Without this shim those
 * requests address Home Assistant itself instead of the add-on. Prefixing every
 * same-origin absolute URL with the runtime ingress base keeps them inside the
 * mount, and works unchanged when the add-on is opened directly (no prefix).
 *
 * Injected into the SPA shell by nginx (see /etc/nginx.conf.template).
 */
(function () {
  var match = location.pathname.match(/^(\/api\/hassio_ingress\/[^\/]+)/);
  if (!match) return;

  var base = match[1];

  function withBase(url) {
    if (typeof url !== "string" || url.charAt(0) !== "/" || url.indexOf("//") === 0) {
      return url;
    }
    if (url === base || url.indexOf(base + "/") === 0) return url;
    return base + url;
  }

  function withBaseWs(url) {
    if (typeof url !== "string") return url;
    if (!/^wss?:\/\//i.test(url)) return withBase(url);
    try {
      var parsed = new URL(url);
      parsed.pathname = withBase(parsed.pathname);
      return parsed.toString();
    } catch (error) {
      return url;
    }
  }

  var nativeFetch = window.fetch;
  if (nativeFetch) {
    window.fetch = function (input, init) {
      if (typeof input === "string") {
        return nativeFetch.call(this, withBase(input), init);
      }
      return nativeFetch.call(this, input, init);
    };
  }

  var nativeOpen = XMLHttpRequest.prototype.open;
  XMLHttpRequest.prototype.open = function () {
    var args = Array.prototype.slice.call(arguments);
    if (args.length > 1) args[1] = withBase(args[1]);
    return nativeOpen.apply(this, args);
  };

  var NativeWebSocket = window.WebSocket;
  if (NativeWebSocket) {
    window.WebSocket = function (url, protocols) {
      var target = withBaseWs(url);
      return protocols === undefined
        ? new NativeWebSocket(target)
        : new NativeWebSocket(target, protocols);
    };
    window.WebSocket.prototype = NativeWebSocket.prototype;
  }

  var NativeEventSource = window.EventSource;
  if (NativeEventSource) {
    window.EventSource = function (url, config) {
      return new NativeEventSource(withBase(url), config);
    };
    window.EventSource.prototype = NativeEventSource.prototype;
  }

  ["pushState", "replaceState"].forEach(function (name) {
    var native = history[name];
    history[name] = function (state, title, url) {
      return native.call(this, state, title, typeof url === "string" ? withBase(url) : url);
    };
  });
})();

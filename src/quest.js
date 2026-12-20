export function questProfile() {
  const params=new URLSearchParams(location.search)
  if(params.get('quest')==='0')return false
  if(params.has('quest')||params.has('apk')||params.get('xr')==='1')return true
  return /Quest|OculusBrowser/i.test(navigator.userAgent)
}

export function xrSessionInit(root=document.body) {
  return {
    optionalFeatures:['local-floor','bounded-floor','layers','hand-tracking','dom-overlay'],
    domOverlay:{root}
  }
}

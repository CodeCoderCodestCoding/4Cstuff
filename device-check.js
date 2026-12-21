function isSupportedDevice() {
    const device = navigator.userAgent.toLowerCase();
    const allowed = (
        !(/android|iphone|mobile|tablet/.test(device)
        || (navigator.maxTouchPoints > 1 && /macintosh/.test(device)))
        && window.innerWidth >= 900
    );
    return allowed
}

function checkDevice() {
    const supported = isSupportedDevice();
    document.querySelectorAll(".game").forEach(game => {
        game.classList.toggle("game-disabled", !supported)
    });
    document.querySelector("#device-warning").style.display = 
       supported ? "none" : "block";
}

checkDevice()
window.addEventListener("resize", checkDevice)
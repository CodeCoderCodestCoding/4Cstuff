const games = {
    tbhge: {
        minWidth: 800,
        minHeight: 600,
        canBeTouchscreen: false,
        element: "#tbhge"
    },
    christmasTree: {
        minWidth: 800,
        minHeight: 800,
        canBeTouchscreen: true,
        element: "#christmasTree"
    }
}

function isSupportedDevice(game) {
    const requirements = games[game]
    if (!requirements) return false;
    const device = navigator.userAgent.toLowerCase();
    const allowed = (
        ((!(/android|iphone|mobile|tablet/.test(device)
        || (navigator.maxTouchPoints > 1 && /macintosh/.test(device))))
        || requirements.canBeTouchscreen)
        && screen.width >= requirements.minWidth
        && screen.height >= requirements.minHeight
    );
    return allowed;
}

function checkDevice() {
    for (const game in games) {
        const supported = isSupportedDevice(game);
        document.querySelector(games[game].element).classList.toggle("game-disabled", !supported);
    }
    const anyUnsupported = Object.keys(games).some(
        game => !isSupportedDevice(game)
    );
    document.querySelector("#device-warning").style.display = 
       anyUnsupported ? "block" : "none";
}

checkDevice();
window.addEventListener("resize", checkDevice);
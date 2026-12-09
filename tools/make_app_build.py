#!/usr/bin/env python3
"""Make the game file for an app build (Android or iOS) from _game/index.html.
(The game is NOT on the website: _game/ is never published. See README.md.)

Usage:  python3 tools/make_app_build.py android 1.5 OUT/index.html

The only difference from the web game is one line: SK8_BUILD gets the platform
and the app version. That switches on the random returning-player ID (app builds
only) and tags every analytics event with platform and app_version.
The version must match versionName in android/app/build.gradle.
"""
import hashlib, os, re, sys

WEB_LINE = "const SK8_BUILD = { platform: 'web', version: '' };"

# iOS only: the game shows its start card, uses the system share sheet, (1.9+) the App Store rating pop-up and (2.0+) REMIND ME reminders when window.SK8Native exists
# (the Android wrapper injects it natively). In the Capacitor iOS app we define it here: share goes through
# the Capacitor bridge to the Share plugin, with the Web Share API as a fallback. Must run before the game script.
IOS_SHIM = (" window.SK8Native = { share: function (s) { try { if (window.Capacitor && Capacitor.nativePromise) "
            "{ Capacitor.nativePromise('Share', 'share', { text: s }).catch(function () {}); } "
            "else if (navigator.share) { navigator.share({ text: s }).catch(function () {}); } } catch (e) {} }, "
            "review: function () { try { if (window.Capacitor && Capacitor.nativePromise) "
            "{ Capacitor.nativePromise('InAppReview', 'requestReview', {}).catch(function () {}); } } catch (e) {} }, "
            # 2.0 REMIND ME: two local reminders (ids 1001, 1002) via @capacitor/local-notifications; dates pass as Date objects (WebKit turns them into NSDate)
            "remind: function (j) { try { var o = JSON.parse(j), C = window.Capacitor; if (!C || !C.nativePromise) return; "
            "C.nativePromise('LocalNotifications', 'cancel', { notifications: [{ id: 1001 }, { id: 1002 }] }).catch(function () {}).then(function () { "
            "if (!o.on || !o.msgs.length) return; return C.nativePromise('LocalNotifications', 'schedule', { notifications: o.msgs.map(function (m, i) { "
            "return { id: 1001 + i, title: 'SK8: Hell Yeah', body: m, schedule: { at: new Date(o.at[i]) } }; }) }); }).catch(function () {}); } catch (e) {} }, "
            "askNotify: function () { var cb = function (ok) { if (window.sk8NotifyResult) window.sk8NotifyResult(ok); }; try { "
            "Capacitor.nativePromise('LocalNotifications', 'requestPermissions', {}).then(function (r) { cb(!!r && r.display === 'granted'); }).catch(function () { cb(false); }); } catch (e) { cb(false); } } };"
            " try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch (e) {}")   # iPhone silent switch: WebKit audio session, iOS 16.4+ (build 1.6 (5) fix)

def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ('android', 'ios') or not re.fullmatch(r'\d+\.\d+(\.\d+)?', sys.argv[2]):
        sys.exit(__doc__)
    platform, version, out = sys.argv[1:]
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_game', 'index.html')
    data = open(src, 'rb').read()
    old = WEB_LINE.encode()
    if data.count(old) != 1:
        sys.exit('STOP: expected exactly one SK8_BUILD line in _game/index.html, found %d' % data.count(old))
    new = ("const SK8_BUILD = { platform: '%s', version: '%s' };" % (platform, version)).encode()
    if platform == 'ios':
        new += IOS_SHIM.encode()
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, 'wb').write(data.replace(old, new))
    print('Wrote %s  (%s %s, %d bytes, md5 %s)' % (out, platform, version, len(data) - len(old) + len(new), hashlib.md5(data.replace(old, new)).hexdigest()))

if __name__ == '__main__':
    main()

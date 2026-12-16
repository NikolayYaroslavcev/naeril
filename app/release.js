// После `gradlew bundleRelease assembleRelease`: кладёт сборки для магазинов рядом, в app/.
// naeril-<версия>.aab – Google Play, naeril-<версия>.apk – RuStore. Без keystore.properties сборки не подписаны, грузить их нельзя.
const fs = require('fs');
const path = require('path');
const out = path.join(__dirname, 'android', 'app', 'build', 'outputs');
const ver = fs.readFileSync(path.join(__dirname, 'android', 'app', 'build.gradle'), 'utf8').match(/versionName "(.+?)"/)[1];
const signed = fs.existsSync(path.join(__dirname, 'android', 'keystore.properties'));
const apk = path.join(out, 'apk', 'release', signed ? 'app-release.apk' : 'app-release-unsigned.apk');
for (const [from, to] of [[path.join(out, 'bundle', 'release', 'app-release.aab'), `naeril-${ver}.aab`], [apk, `naeril-${ver}.apk`]]) {
  fs.copyFileSync(from, path.join(__dirname, to));
  console.log(`${to}: ${(fs.statSync(from).size / 1e6).toFixed(1)} МБ`);
}
if (!signed) console.log('Без подписи: нет android/keystore.properties. Для магазинов см. store/ЧЕКЛИСТ.md, «Ключ подписи».');

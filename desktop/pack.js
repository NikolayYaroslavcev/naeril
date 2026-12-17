// Windows x64 и Linux x64 в dist/desktop/, затем ZIP каждой папки для itch.io.
const path = require('path');
const { execFileSync } = require('child_process');
const { packager } = require('@electron/packager');
const root = path.join(__dirname, '..');
const out = path.join(root, 'dist', 'desktop');

(async () => {
  for (const platform of ['win32', 'linux']) {
    const [dir] = await packager({
      dir: __dirname, out, platform, arch: 'x64', overwrite: true, asar: true,
      name: 'Naeril', executableName: platform === 'win32' ? 'Naeril' : 'naeril',
      icon: path.join(__dirname, 'icon.ico'),
      ignore: [/^\/(build|pack)\.js$/, /^\/icon\.ico$/, /^\/node_modules\/\.cache/],
      win32metadata: { ProductName: 'Naeril: A Thousand-Year Journey', FileDescription: 'Naeril' },
    });
    const zip = path.join(root, 'dist', `naeril-${platform === 'win32' ? 'windows' : 'linux'}.zip`);
    execFileSync('python', ['-c', 'import shutil,sys; shutil.make_archive(sys.argv[1][:-4], "zip", sys.argv[2])', zip, dir]);
    console.log(zip);
  }
})();

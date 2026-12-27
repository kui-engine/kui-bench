// Electron Forge 配置：取自官方模板（create-electron-app 默认模板），去掉只在 Linux / macOS 上用的 deb / rpm maker。
// 额外两项只为可复现的测评：electronZipDir 指向测评仓库缓存里已核对 SHA-256 的官方运行时 zip（不在打包时联网下载）；
// 程序名固定为 bench.exe。
const { FusesPlugin } = require('@electron-forge/plugin-fuses');
const { FuseV1Options, FuseVersion } = require('@electron/fuses');

module.exports = {
  packagerConfig: {
    asar: true,
    name: 'bench',
    executableName: 'bench',
    electronZipDir: process.env.BENCH_ELECTRON_ZIP_DIR || undefined,
  },
  rebuildConfig: {},
  makers: [
    { name: '@electron-forge/maker-squirrel', config: { name: 'bench' } },
    { name: '@electron-forge/maker-zip', platforms: ['win32'] },
  ],
  plugins: [
    { name: '@electron-forge/plugin-auto-unpack-natives', config: {} },
    // Fuses：打包时开关 Electron 的部分功能（官方模板的默认值，Release 配置）
    new FusesPlugin({
      version: FuseVersion.V1,
      [FuseV1Options.RunAsNode]: false,
      [FuseV1Options.EnableCookieEncryption]: true,
      [FuseV1Options.EnableNodeOptionsEnvironmentVariable]: false,
      [FuseV1Options.EnableNodeCliInspectArguments]: false,
      [FuseV1Options.EnableEmbeddedAsarIntegrityValidation]: true,
      [FuseV1Options.OnlyLoadAppFromAsar]: true,
    }),
  ],
};

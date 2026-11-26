{{flutter_js}}
{{flutter_build_config}}

// Give each release a distinct script URL so an older browser cache cannot
// pair a new detector response with stale teaching UI.
const currentzeroRelease = {{flutter_service_worker_version}};
for (const build of _flutter.buildConfig.builds) {
  if (build.mainJsPath) {
    build.mainJsPath += '?release=' + encodeURIComponent(currentzeroRelease);
  }
}
_flutter.loader.load({
  serviceWorkerSettings: {
    serviceWorkerVersion: currentzeroRelease
  }
});

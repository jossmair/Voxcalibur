// MSIX-only helper: retrieve/mutate the native startup task, or launch minimized.
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <shellapi.h>
#include <winrt/Windows.Foundation.h>
#include <winrt/Windows.ApplicationModel.h>
#include <filesystem>
#include <winrt/Windows.Foundation.Collections.h>
#include <winrt/Windows.Services.Store.h>
#include <string>
#include "StartupPolicy.h"

namespace {
constexpr auto kTaskId = L"VoxcaliburStartup";

int LaunchMinimized() {
    std::wstring ownPath(32768, L'\0');
    DWORD length = GetModuleFileNameW(nullptr, ownPath.data(), static_cast<DWORD>(ownPath.size()));
    if (length == 0 || length >= ownPath.size()) return 102;
    ownPath.resize(length);
    const auto directory = std::filesystem::path(ownPath).parent_path();
    const auto application = directory / L"Voxcalibur.exe";
    std::wstring command = L"\"" + application.wstring() + L"\" --minimized";
    STARTUPINFOW startup{};
    startup.cb = sizeof(startup);
    PROCESS_INFORMATION process{};
    if (!CreateProcessW(application.c_str(), command.data(), nullptr, nullptr, FALSE,
                        0, nullptr, directory.c_str(), &startup, &process)) return 102;
    CloseHandle(process.hThread);
    CloseHandle(process.hProcess);
    return 0;
}

int TaskAction(std::wstring_view action) {
    using winrt::Windows::ApplicationModel::StartupTask;
    if (action == L"--check-update" || action == L"--install-update") {
        using namespace winrt::Windows::Services::Store;
        winrt::init_apartment(winrt::apartment_type::multi_threaded);
        auto store = StoreContext::GetDefault();
        auto updates = store.GetAppAndOptionalStorePackageUpdatesAsync().get();
        if (!updates.Size()) return 0;
        if (action == L"--check-update") return 10;
        if (!store.CanSilentlyDownloadStorePackageUpdates()) return 11;
        auto result = store.TrySilentDownloadAndInstallStorePackageUpdatesAsync(updates).get();
        return result.OverallState() == StorePackageUpdateState::Completed ? 0 : 11;
    }
    if (action != L"--status" && action != L"--enable" && action != L"--disable") return 100;
    // Full-trust desktop task, not UWP UI consent. The short-lived MTA
    // helper keeps the actual application's Qt thread responsive.
    winrt::init_apartment(winrt::apartment_type::multi_threaded);
    struct NativeTask {
        StartupTask task = StartupTask::GetAsync(kTaskId).get();
        int State() { return static_cast<int>(task.State()); }
        int Enable() { return static_cast<int>(task.RequestEnableAsync().get()); }
        int Disable() {
            task.Disable();
            return static_cast<int>(StartupTask::GetAsync(kTaskId).get().State());
        }
    } native;
    return voxcalibur_startup::Apply(native, action);
}
}

int WINAPI wWinMain(HINSTANCE, HINSTANCE, PWSTR, int) {
    int argc = 0;
    wchar_t** argv = CommandLineToArgvW(GetCommandLineW(), &argc);
    if (!argv) return 100;
    int result;
    try {
        result = argc == 1 ? LaunchMinimized() : argc == 2 ? TaskAction(argv[1]) : 100;
    } catch (...) {
        result = 101;
    }
    LocalFree(argv);
    return result;
}

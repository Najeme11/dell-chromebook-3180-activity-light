//go:build windows

// Dell Activity Light launcher.
// Writes the embedded page to %LOCALAPPDATA%\DellActivityLight and opens it as its own
// app window in Chrome (or Edge). The page talks to the light through the browser's WebHID.
package main

import (
	_ "embed"
	"net/url"
	"os"
	"os/exec"
	"path/filepath"
	"syscall"
	"unsafe"
)

//go:embed index.html
var page []byte

func messageBox(title, text string) {
	mb := syscall.NewLazyDLL("user32.dll").NewProc("MessageBoxW")
	t, _ := syscall.UTF16PtrFromString(title)
	m, _ := syscall.UTF16PtrFromString(text)
	mb.Call(0, uintptr(unsafe.Pointer(m)), uintptr(unsafe.Pointer(t)), 0x40) // MB_ICONINFORMATION
}

func findBrowser() string {
	roots := []string{os.Getenv("ProgramFiles"), os.Getenv("ProgramFiles(x86)"), os.Getenv("LOCALAPPDATA")}
	rel := []string{
		`Google\Chrome\Application\chrome.exe`,
		`Microsoft\Edge\Application\msedge.exe`,
	}
	for _, r := range rel { // Chrome first, then Edge
		for _, root := range roots {
			if root == "" {
				continue
			}
			p := filepath.Join(root, r)
			if _, err := os.Stat(p); err == nil {
				return p
			}
		}
	}
	for _, name := range []string{"chrome.exe", "msedge.exe"} {
		if p, err := exec.LookPath(name); err == nil {
			return p
		}
	}
	return ""
}

func main() {
	base := os.Getenv("LOCALAPPDATA")
	if base == "" {
		base = os.TempDir()
	}
	dir := filepath.Join(base, "DellActivityLight")
	if err := os.MkdirAll(dir, 0o755); err != nil {
		messageBox("Dell Activity Light", "Could not create the folder:\n"+dir+"\n\n"+err.Error())
		return
	}
	file := filepath.Join(dir, "index.html")
	if err := os.WriteFile(file, page, 0o644); err != nil {
		messageBox("Dell Activity Light", "Could not write the page:\n"+file+"\n\n"+err.Error())
		return
	}

	u := url.URL{Scheme: "file", Path: "/" + filepath.ToSlash(file), RawQuery: "app=1"}

	browser := findBrowser()
	if browser == "" {
		messageBox("Dell Activity Light",
			"Google Chrome (or Microsoft Edge) was not found.\n\nThe light needs Chrome 89 or newer. Please install Chrome, then open this program again.")
		return
	}
	cmd := exec.Command(browser, "--app="+u.String(), "--window-size=580,900")
	if err := cmd.Start(); err != nil {
		messageBox("Dell Activity Light", "Could not start the browser:\n"+err.Error())
	}
}

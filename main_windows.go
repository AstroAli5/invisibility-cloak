//go:build windows

package main

import (
	"os/exec"

	"github.com/jchv/go-webview2"
	"golang.org/x/sys/windows"
)

func openFolder(dir string) { exec.Command("explorer", dir).Start() }

func main() {
	addr, err := serve()
	if err != nil {
		fail("Couldn't start: " + err.Error())
		return
	}
	width, height := windowSize(1280, 820)
	w := webview2.NewWithOptions(webview2.WebViewOptions{
		AutoFocus:     true,
		WindowOptions: webview2.WindowOptions{Title: "Invisibility Cloak", Width: width, Height: height, Center: true, IconId: 1},
	})
	if w == nil {
		fail("Invisibility Cloak needs the Microsoft Edge WebView2 Runtime, which normally comes with Windows 10 and 11.\n\n" +
			"Install it from https://go.microsoft.com/fwlink/p/?LinkId=2124703 and open the app again.")
		return
	}
	defer w.Destroy()
	w.Navigate("http://" + addr + "/")
	w.Run()
}

// windowSize makes the app sharp on scaled displays (125%, 150%...) and returns the wanted
// size in physical pixels, shrunk to fit small screens.
func windowSize(w, h float64) (uint, uint) {
	user32 := windows.NewLazySystemDLL("user32.dll")
	scale := 1.0
	if p := user32.NewProc("SetProcessDpiAwarenessContext"); p.Find() == nil {
		p.Call(^uintptr(3)) // DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2 (-4)
		if dpi, _, _ := user32.NewProc("GetDpiForSystem").Call(); dpi > 0 {
			scale = float64(dpi) / 96
		}
	}
	metrics := user32.NewProc("GetSystemMetrics")
	sw, _, _ := metrics.Call(0) // SM_CXSCREEN
	sh, _, _ := metrics.Call(1) // SM_CYSCREEN
	return uint(min(w*scale, float64(sw)*0.92)), uint(min(h*scale, float64(sh)*0.88))
}

func fail(msg string) {
	title, _ := windows.UTF16PtrFromString("Invisibility Cloak")
	text, _ := windows.UTF16PtrFromString(msg)
	windows.MessageBox(0, text, title, windows.MB_ICONERROR)
}

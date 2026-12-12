//go:build !windows

package main

import (
	"fmt"
	"os/exec"
)

func openFolder(dir string) { exec.Command("xdg-open", dir).Start() }

// Dev entry point on Linux/macOS: serve the page and print where to open it.
func main() {
	addr, err := serve()
	if err != nil {
		panic(err)
	}
	fmt.Println("http://" + addr + "/")
	select {}
}

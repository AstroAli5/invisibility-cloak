package main

import (
	"embed"
	"io"
	"io/fs"
	"net"
	"net/http"
	"os"
	"path/filepath"
	"strings"
)

//go:embed web
var webFiles embed.FS

var outDir = func() string {
	home, _ := os.UserHomeDir()
	return filepath.Join(home, "Videos", "Invisibility Cloak")
}()

// serve starts the local page server and returns its address. The fixed port keeps the
// page's origin the same between runs; if another copy of the app holds it, any port works.
func serve() (string, error) {
	ln, err := net.Listen("tcp", "127.0.0.1:47613")
	if err != nil {
		if ln, err = net.Listen("tcp", "127.0.0.1:0"); err != nil {
			return "", err
		}
	}
	addr := ln.Addr().String()
	page, _ := fs.Sub(webFiles, "web")
	mux := http.NewServeMux()
	mux.Handle("/", http.FileServer(http.FS(page)))
	mux.HandleFunc("/save", ownPage(addr, save))
	mux.HandleFunc("/open", ownPage(addr, func(w http.ResponseWriter, r *http.Request) {
		os.MkdirAll(outDir, 0o755)
		openFolder(outDir)
	}))
	go http.Serve(ln, mux)
	return addr, nil
}

// ownPage lets through only POSTs from the app's own page, so websites open in a normal
// browser on the same PC can't write files through it.
func ownPage(addr string, h http.HandlerFunc) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost || r.Host != addr || r.Header.Get("Origin") != "http://"+addr {
			http.Error(w, "forbidden", http.StatusForbidden)
			return
		}
		h(w, r)
	}
}

// save writes the request body (a clip or photo) into Videos\Invisibility Cloak.
func save(w http.ResponseWriter, r *http.Request) {
	name := filepath.Base(r.URL.Query().Get("name"))
	switch strings.ToLower(filepath.Ext(name)) {
	case ".mp4", ".webm", ".png":
	default:
		http.Error(w, "bad file type", http.StatusBadRequest)
		return
	}
	path := filepath.Join(outDir, name)
	err := os.MkdirAll(outDir, 0o755)
	if err == nil {
		err = writeFile(path, r.Body)
	}
	if err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
		return
	}
	io.WriteString(w, path)
}

func writeFile(path string, body io.Reader) error {
	f, err := os.Create(path)
	if err != nil {
		return err
	}
	_, err = io.Copy(f, body)
	if cerr := f.Close(); err == nil {
		err = cerr
	}
	if err != nil {
		os.Remove(path)
	}
	return err
}

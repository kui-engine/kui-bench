// Package aastart 只做一件事：在 main 包与 Wails 的包初始化之前取一次 QueryPerformanceCounter。
//
// Go 按「依赖已就绪的包里，导入路径排在最前的先初始化」的顺序做包初始化（Go 1.21 起的规定），
// 本包只依赖 syscall / unsafe，路径 `bench/aastart` 排在 `github.com/...` 之前，所以它的 T 是
// 「Go 运行时与标准库底层包就绪之后、Wails 及其依赖初始化之前」的 QPC，用来当 BENCH ready 行里的 start=
// （契约：进程入口最早能取到的时刻）。Go 没有 main 之前的用户钩子，这是最接近的位置。
package aastart

import (
	"syscall"
	"unsafe"
)

var (
	k32 = syscall.NewLazyDLL("kernel32.dll")
	qpc = k32.NewProc("QueryPerformanceCounter")
	qpf = k32.NewProc("QueryPerformanceFrequency")
)

// T 是本包初始化时的 QPC 原始计数。
var T = QPC()

// QPC 返回当前 QueryPerformanceCounter 原始计数（与测量脚本同一时钟）。
func QPC() int64 {
	var v int64
	qpc.Call(uintptr(unsafe.Pointer(&v)))
	return v
}

// Freq 返回 QueryPerformanceFrequency。
func Freq() int64 {
	var v int64
	qpf.Call(uintptr(unsafe.Pointer(&v)))
	return v
}

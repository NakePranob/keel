// Package apperror is the one error type every module hands its handler.
// Its fields are this project's error contract; httpx renders it.
package apperror

import "net/http"

type Error struct {
	Status  int
	Code    string
	Message string
	Details map[string]string
	cause   error
}

func (e *Error) Error() string { return e.Message }
func (e *Error) Unwrap() error { return e.cause }

func New(status int, code, msg string) *Error {
	return &Error{Status: status, Code: code, Message: msg}
}

func Validation(msg string, details map[string]string) *Error {
	return &Error{Status: http.StatusBadRequest, Code: "VALIDATION_ERROR", Message: msg, Details: details}
}

// Internal hides the cause from the client; httpx logs it.
func Internal(cause error) *Error {
	return &Error{Status: http.StatusInternalServerError, Code: "INTERNAL", Message: "internal server error", cause: cause}
}

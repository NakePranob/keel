// Package httpx owns this project's response contract: success is
// {"data": ...}, a list adds "page", an error is {"error": {...}}.
// Handlers never write JSON themselves.
package httpx

import (
	"encoding/json"
	"errors"
	"log/slog"
	"net/http"
	"strconv"

	"example.com/shop/lib/apperror"
)

type Page struct{ Limit, Offset int }

// ParsePage reads ?limit=&offset=, default 20, capped at 100.
func ParsePage(r *http.Request) Page {
	p := Page{Limit: 20}
	if v, err := strconv.Atoi(r.URL.Query().Get("limit")); err == nil && v > 0 {
		p.Limit = min(v, 100)
	}
	if v, err := strconv.Atoi(r.URL.Query().Get("offset")); err == nil && v >= 0 {
		p.Offset = v
	}
	return p
}

// ParseID reads the {id} path value.
func ParseID(r *http.Request) (int64, error) {
	id, err := strconv.ParseInt(r.PathValue("id"), 10, 64)
	if err != nil || id <= 0 {
		return 0, apperror.Validation("invalid id", nil)
	}
	return id, nil
}

func Decode(r *http.Request, dst any) error {
	if err := json.NewDecoder(r.Body).Decode(dst); err != nil {
		return apperror.Validation("invalid json body", nil)
	}
	return nil
}

func OK(w http.ResponseWriter, status int, v any) {
	write(w, status, map[string]any{"data": v})
}

func List(w http.ResponseWriter, items any, total int, p Page) {
	write(w, http.StatusOK, map[string]any{
		"data": items,
		"page": map[string]int{"limit": p.Limit, "offset": p.Offset, "total": total},
	})
}

func Fail(w http.ResponseWriter, err error) {
	var ae *apperror.Error
	if !errors.As(err, &ae) {
		ae = apperror.Internal(err)
	}
	if cause := ae.Unwrap(); cause != nil {
		slog.Error("request failed", "error", cause)
	}
	write(w, ae.Status, map[string]any{"error": map[string]any{
		"code": ae.Code, "message": ae.Message, "details": ae.Details,
	}})
}

func write(w http.ResponseWriter, status int, v any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(v)
}

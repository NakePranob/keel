// Package tag labels products. A lean module: list and create only.
package tag

import (
	"context"
	"database/sql"
	"errors"
	"net/http"
	"strings"
	"time"

	"example.com/shop/lib/apperror"
	"example.com/shop/lib/httpx"
)

type Tag struct {
	ID        int64     `json:"id"`
	Name      string    `json:"name"`
	CreatedAt time.Time `json:"created_at"`
}

var ErrEmptyName = errors.New("tag name is required")

func toAppError(err error) error {
	if errors.Is(err, ErrEmptyName) {
		return apperror.Validation("tag name is required", map[string]string{"name": "must not be empty"})
	}
	return apperror.Internal(err)
}

type Handler struct{ db *sql.DB }

func New(db *sql.DB) *Handler { return &Handler{db: db} }

func (h *Handler) Register(mux *http.ServeMux) {
	mux.HandleFunc("GET /api/tags", h.list)
	mux.HandleFunc("POST /api/tags", h.create)
}

func (h *Handler) list(w http.ResponseWriter, r *http.Request) {
	p := httpx.ParsePage(r)
	items, total, err := list(r.Context(), h.db, p.Limit, p.Offset)
	if err != nil {
		httpx.Fail(w, toAppError(err))
		return
	}
	httpx.List(w, items, total, p)
}

func (h *Handler) create(w http.ResponseWriter, r *http.Request) {
	var in struct {
		Name string `json:"name"`
	}
	if err := httpx.Decode(r, &in); err != nil {
		httpx.Fail(w, err)
		return
	}
	name := strings.TrimSpace(in.Name)
	if name == "" {
		httpx.Fail(w, toAppError(ErrEmptyName))
		return
	}
	t := Tag{Name: name}
	err := h.db.QueryRowContext(r.Context(),
		`INSERT INTO tags (name) VALUES ($1) RETURNING id, created_at`, name).Scan(&t.ID, &t.CreatedAt)
	if err != nil {
		httpx.Fail(w, toAppError(err))
		return
	}
	httpx.OK(w, http.StatusCreated, t)
}

func list(ctx context.Context, db *sql.DB, limit, offset int) ([]Tag, int, error) {
	var total int
	if err := db.QueryRowContext(ctx, `SELECT count(*) FROM tags`).Scan(&total); err != nil {
		return nil, 0, err
	}
	rows, err := db.QueryContext(ctx, `SELECT id, name, created_at FROM tags ORDER BY name LIMIT $1 OFFSET $2`, limit, offset)
	if err != nil {
		return nil, 0, err
	}
	defer rows.Close()
	out := []Tag{}
	for rows.Next() {
		var t Tag
		if err := rows.Scan(&t.ID, &t.Name, &t.CreatedAt); err != nil {
			return nil, 0, err
		}
		out = append(out, t)
	}
	return out, total, rows.Err()
}

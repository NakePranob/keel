package main

import (
	"database/sql"
	"net/http"

	"example.com/shop/services/tag"
)

// routes registers every module, one line each. New modules are copied from
// the templates in .conventions/templates.
func routes(db *sql.DB) *http.ServeMux {
	mux := http.NewServeMux()
	tag.New(db).Register(mux)
	return mux
}

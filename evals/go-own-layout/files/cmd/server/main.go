package main

import (
	"database/sql"
	"log"
	"net/http"
	"os"
)

func main() {
	// The fixture registers no driver; a real project imports one (pgx).
	db, err := sql.Open("pgx", os.Getenv("DATABASE_URL"))
	if err != nil {
		log.Fatal(err)
	}
	defer db.Close()
	log.Fatal(http.ListenAndServe(":8080", routes(db)))
}

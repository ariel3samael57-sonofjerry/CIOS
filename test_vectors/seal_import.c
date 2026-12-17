static const char *seal_import_vectors[] = {
	"pkg:core",
	"pkg:std",
	NULL
};
int seal_import_ok(const char *s) { return s && *s; }

/* syntax test vectors for AI lang type checker */
static const char *syntax_vectors[] = {
	"fn add(a:i32,b:i32)->i32 { a+b }",
	"type T = {x:i32,y:i32}",
	"let x:i32 = 42",
	0
};

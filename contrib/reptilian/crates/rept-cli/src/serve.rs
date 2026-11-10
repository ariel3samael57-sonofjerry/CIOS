pub fn serve(port: u16) -> Result<(), String> {
    rept_runtime::wire_server::run(port).map_err(|e| e.to_string())
}

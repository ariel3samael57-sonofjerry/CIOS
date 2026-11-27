use std::fs::File;
use std::io::Write;
use std::io::BufWriter;
use std::io::BufReader;

fn main() -> std::io::Result<()> {
    let mut writer = BufWriter::new(BufReader::new(File::open("tests/sched-pick.c").unwrap()));
    let mut writer = writer.unwrap();
    writer.write_all(b"test\n")?;
    writer.flush()?;

    Ok(())
}

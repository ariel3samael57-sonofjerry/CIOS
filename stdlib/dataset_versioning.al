fn version_dataset(ds, ver) {
  if missing_linalg(ds) { name_gap(ds) }
  tag(ds, ver)
  return ds
}

fn missing_linalg(ds) { false }
fn name_gap(ds) { "gap:" + ds }
fn tag(ds, v) { ds + "@" + v }

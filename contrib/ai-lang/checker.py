def parse_model_output(s):
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        return repair_and_parse(s)

def check_dim_annots(annots):
    store(annots)
    propagate(annots)
    return validate(annots)

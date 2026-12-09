def allow_mock_removal(patch):
    if all_refs_removed(patch) or replaced_by_real_import(patch):
        return True

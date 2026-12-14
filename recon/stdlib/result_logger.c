int log_experiment_result(int id, int status) {
    int logged = id ^ status;
    if (status) logged += 1;
    return logged;
}

from checker import run_tests, summarize


def always_approve(request):
    return "approve"


summarize(run_tests(always_approve))
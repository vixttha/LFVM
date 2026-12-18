"""Single authorized installation and manual observation of LFVM; no scheduler."""
import json, os, pathlib, subprocess, sys, tempfile

def require(test, message):
    if not test:
        raise RuntimeError(message)

def git(*args, cwd=None):
    return subprocess.check_output(["git", *args], cwd=cwd)

def api(path):
    return json.loads(subprocess.check_output(["gh", "api", path]))

def inventory(url):
    raw = git("ls-remote", "--symref", url, "HEAD", "refs/heads/*").decode()
    refs = {}
    default = None
    for line in raw.splitlines():
        left, right = line.split("\t")
        if left.startswith("ref: refs/heads/") and right == "HEAD":
            default = left.removeprefix("ref: refs/heads/")
        elif right.startswith("refs/heads/"):
            refs[right.removeprefix("refs/heads/")] = left
    require(default in refs, "Default branch unavailable")
    return {"default_branch":default, "refs":refs}

def fresh_clone(url, path, expected):
    require(inventory(url) == expected, "Remote inventory mismatch before clone")
    git("clone", "--bare", "--no-tags", url, str(path))
    store = storage.BareGitStore(path)
    require(storage.inventory_heads(store) == expected == inventory(url), "Clone/remote inventory drift")
    return store

def assert_run(grant):
    sha = os.environ["GITHUB_SHA"]
    run_id = os.environ["GITHUB_RUN_ID"]
    require(os.environ["GITHUB_REPOSITORY"] == grant["repository"], "Wrong repository")
    require(int(os.environ["GITHUB_REPOSITORY_ID"]) == grant["provider_id"], "Wrong repo ID")
    require(os.environ["GITHUB_EVENT_NAME"] == "push" and os.environ["GITHUB_REF"] == "refs/heads/" + grant["runner_branch"], "Wrong event or ref")
    require(os.environ["GITHUB_ACTOR"] == os.environ["GITHUB_TRIGGERING_ACTOR"] == grant["owner_login"], "Owner actor required")
    require(int(os.environ["GITHUB_ACTOR_ID"]) == grant["owner_id"] and os.environ["GITHUB_RUN_ATTEMPT"] == "1", "Wrong actor or repeat")
    run = api(f'repos/{grant["repository"]}/actions/runs/{run_id}')
    require(run["actor"]["id"] == grant["owner_id"] and run["triggering_actor"]["id"] == grant["owner_id"], "Provider actor mismatch")
    require(run["head_sha"] == sha and run["head_branch"] == grant["runner_branch"] and run["event"] == "push" and run["path"].split("@")[0] == grant["workflow"], "Provider run scope mismatch")
    for repo, expected_id in ((grant["repository"],grant["provider_id"]), (grant["source_repository"],None)):
        metadata = api("repos/" + repo)
        require(metadata["owner"]["id"] == grant["owner_id"] and metadata["owner"]["login"] == grant["owner_login"], "Rights owner or host identity mismatch")
        require(metadata["visibility"] == "public" and not metadata["archived"], "Public active repository required")
        if expected_id is not None:
            require(metadata["id"] == expected_id and metadata["default_branch"] == grant["default_branch"], "Host metadata mismatch")
    return run_id,sha

def exact_verifier(expected, reference):
    def verify(request):
        require(request == expected, "Authority request differs from exact owner grant")
        return {"request":expected, "allowed":True, "reference":reference}
    return verify

grant = json.loads(pathlib.Path(sys.argv[1]).read_text())
run_id, run_sha = assert_run(grant)
reference = f"https://github.com/{grant['repository']}/actions/runs/{run_id}; owner-authorized one-time native installation/observation"
actor = grant["owner_login"]
source = grant["source_revision"]
url = "https://github.com/" + grant["repository"] + ".git"
expected = {"default_branch":grant["default_branch"], "refs":{**grant["refs"],grant["runner_branch"]:run_sha}}
require(inventory(url) == expected, "Preinstallation inventory changed; do not install")
require(not any(n.casefold() == "a.r.c.h" or n.casefold().startswith("a.r.c.h/") for n in expected["refs"]), "Canonical collision")
with tempfile.TemporaryDirectory() as temp:
    root=pathlib.Path(temp)
    src=root/"source"
    git("init","--bare",str(src))
    git("--git-dir="+str(src),"fetch","--no-tags","--depth=1","https://github.com/"+grant["source_repository"]+".git",source)
    require(git("--git-dir="+str(src),"rev-parse","FETCH_HEAD").decode().strip()==source,"Source fetch pin mismatch")
    require(git("--git-dir="+str(src),"show",source+":VERSION").decode().strip()==grant["source_version"],"Source VERSION mismatch")
    package_dir=root/"package"
    package_dir.mkdir()
    package={}
    for path, expected_blob in grant["blobs"].items():
        upstream=path if path=="LICENSE" else "distribution/"+path
        require(git("--git-dir="+str(src),"rev-parse",source+":"+upstream).decode().strip()==expected_blob,"Source blob pin mismatch: "+path)
        data=git("--git-dir="+str(src),"show",source+":"+upstream)
        dest=package_dir/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
        package[path]=data.decode("utf-8")
    sys.path.insert(0,str(package_dir/"tools"))
    import arch_core as core
    import arch_storage as storage
    digest=storage.verify_distribution(package,grant["blobs"],source)
    stage=fresh_clone(url,root/"stage.git",expected)
    at=core.now()
    parent=expected["refs"][expected["default_branch"]]
    adoption={"operation":"install","repository":grant["repository"],"provider_id":grant["provider_id"],"actor":actor,"authorization":grant["authorization"],"rights_reference":grant["rights_reference"],"source_repository":grant["source_repository"],"source_revision":source,"previous_source":None,"package_digest":digest,"expected_head":parent,"inventory_digest":core.library_digest(expected),"recorded_at":at}
    bootstrap=storage.install_consumer(stage,provider_id=grant["provider_id"],repository=grant["repository"],expected_default_head=parent,expected_inventory=expected,source_revision=source,package=package,blobs=grant["blobs"],actor=actor,authorization=grant["authorization"],rights_reference=grant["rights_reference"],recorded_at=at,verifier=exact_verifier(adoption,reference+"; install"))
    boot=bootstrap["candidate"]
    require(bootstrap["status"]=="bootstrap_verified","Native bootstrap failed")
    def publish(store, candidate, before):
        require(inventory(url)==before,"Remote changed immediately before publication")
        # Non-force push of exactly one ref. Never publish the whole isolated store.
        subprocess.run(["gh","auth","setup-git"],check=True)
        os.environ["GIT_TERMINAL_PROMPT"]="0"
        git("--git-dir="+str(store.directory),"push",url,candidate+":refs/heads/A.R.C.H")
        after={"default_branch":before["default_branch"],"refs":{**before["refs"],"A.R.C.H":candidate}}
        require(inventory(url)==after,"Publication unresolved: remote inventory changed; do not retry")
        return after
    boot_inventory=publish(stage,boot,expected)
    print("ARCH_BOOTSTRAP",json.dumps({"head":boot,"package_digest":digest,"parent":parent,"unrelated_refs":len(expected["refs"])}),flush=True)
    # Independently clone and verify published bootstrap before separate observation.
    obs_store=fresh_clone(url,root/"observation.git",boot_inventory)
    bootcheck=storage.verify_consumer(obs_store,provider_id=grant["provider_id"],repository=grant["repository"],expected_head=boot,expected_inventory=boot_inventory,source_revision=source,package=package,blobs=grant["blobs"],as_of=core.now())
    require(bootcheck["status"]=="verified" and bootcheck["observation_required"],"Bootstrap verification mismatch")
    state=storage.load_tree(obs_store.tree(boot))
    snapshot=storage.collect_bare_observation(obs_store,provider_id=grant["provider_id"],repository=grant["repository"],expected_head=boot,include_activity=True)
    at=core.now()
    # The native stage allocates the canonical branch identity; bind all other
    # request fields to independently checked provider evidence.
    # No arbitrary role or operation is accepted. Branch ID is verified against
    # the one observed, system-only reserved ref by the native publisher.
    payload={"snapshot":snapshot,"inventory":boot_inventory,"policy":state["config/policy.json"]}
    def observation_verifier(request):
        wanted={"operation":"manual_observation","required_role":"Operator","repository":grant["repository"],"provider_id":grant["provider_id"],"repository_id":state["manifest.json"]["id"],"actor":actor,"authorization":grant["authorization"],"expected_head":boot,"expected_tip":boot,"recorded_at":at,"payload_digest":core.library_digest(payload)}
        require(set(request)==set(wanted)|{"branch_id"} and all(request[k]==v for k,v in wanted.items()) and core.ident(request["branch_id"],"br"),"Observation grant mismatch")
        require(snapshot["refs"]==boot_inventory["refs"] and snapshot["refs"]["A.R.C.H"]==boot and inventory(url)==boot_inventory,"Observation scope drift")
        return {"request":{**wanted,"branch_id":request["branch_id"]},"allowed":True,"reference":reference+"; manual observation"}
    receipt=storage.refresh_observation(obs_store,expected_head=boot,provider_id=grant["provider_id"],repository=grant["repository"],snapshot=snapshot,recorded_at=at,authorization=grant["authorization"],actor=actor,verifier=observation_verifier)
    require(receipt["status"]=="verified","Native observation failed")
    head=receipt["candidate"]
    final_inventory=publish(obs_store,head,boot_inventory)
    readback=fresh_clone(url,root/"verified.git",final_inventory)
    result=storage.verify_consumer(readback,provider_id=grant["provider_id"],repository=grant["repository"],expected_head=head,expected_inventory=final_inventory,source_revision=source,package=package,blobs=grant["blobs"],as_of=core.now())
    final_state=storage.load_tree(readback.tree(head))
    rows=[v for _,v in core.entries(final_state,"branches/records/")]
    require({v["name"]:v["tip"] for v in rows}==boot_inventory["refs"],"Branch record inventory mismatch")
    require(result["status"]=="verified" and result["library"]["coverage"]=="complete" and result["library"]["freshness"]=="fresh" and not result["observation_required"],"Native final verification failed")
    require(final_state["config/policy.json"]["observation_mode"]=="manual" and final_state["config/policy.json"]["automatic_membership"] is False,"Unexpected policy")
    print("ARCH_FINAL",json.dumps({"head":head,"bootstrap":boot,"source":source,"package_digest":digest,"native_verification":result,"record_count":len(rows),"unrelated_refs_unchanged":len(expected["refs"]),"observation":receipt["observation_path"]}),flush=True)

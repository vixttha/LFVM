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

# Source and branch decisions are pinned in the owner-authorized grant.
grant = json.loads(pathlib.Path(sys.argv[1]).read_text())
run_id, run_sha = assert_run(grant)
repo = grant["repository"]
actor = grant["owner_login"]
source = grant["source_revision"]
url = "https://github.com/" + repo + ".git"
reference = f"https://github.com/{repo}/actions/runs/{run_id}; owner-delegated exact LFVM metadata reconciliation only"
expected = {"default_branch":grant["default_branch"], "refs":{**grant["refs"],grant["runner_branch"]:run_sha}}
require(inventory(url)==expected,"Original refs changed; stop")
require(set(grant["items"])==set(expected["refs"]), "Grant does not cover exact inventory")
with tempfile.TemporaryDirectory() as temp:
    root=pathlib.Path(temp)
    src=root/"source.git"
    git("init","--bare",str(src))
    git("--git-dir="+str(src),"fetch","--no-tags","--depth=1","https://github.com/"+grant["source_repository"]+".git",source)
    require(git("--git-dir="+str(src),"rev-parse","FETCH_HEAD").decode().strip()==source,"Source pin mismatch")
    require(git("--git-dir="+str(src),"show",source+":VERSION").decode().strip()==grant["source_version"],"Version mismatch")
    package_dir=root/"package"; package_dir.mkdir()
    package={}
    for path, blob in grant["blobs"].items():
        upstream=path if path=="LICENSE" else "distribution/"+path
        require(git("--git-dir="+str(src),"rev-parse",source+":"+upstream).decode().strip()==blob,"Source blob pin mismatch")
        data=git("--git-dir="+str(src),"show",source+":"+upstream)
        dest=package_dir/path; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(data)
        package[path]=data.decode()
    sys.path.insert(0,str(package_dir/"tools"))
    import arch_core as core
    import arch_storage as storage
    stage=fresh_clone(url,root/"stage.git",expected)
    original=stage.head()
    result=storage.verify_consumer(stage,provider_id=grant["provider_id"],repository=repo,expected_head=original,expected_inventory=expected,source_revision=source,package=package,blobs=grant["blobs"],as_of=core.now())
    require(result["status"]=="verified","Installed package or view integrity failed")
    orig_files=stage.tree(original)
    state=storage.load_tree(orig_files)
    require(not core.pending_metadata_requests(state) and not core.pending_rename_requests(state),"Pending operation")
    require(not core.entries(state,"workspace/memberships/") and not any(core.lifecycle_events(state,row["id"]) for _,row in core.entries(state,"branches/records/")),"Already-classified state; reconcile instead")
    require(not api("repos/"+repo+"/pulls?state=open&per_page=100") and not api("repos/"+repo+"/issues?state=open&per_page=100") and not api("repos/"+repo+"/releases?per_page=100"),"Project status evidence changed")
    for name,item in grant["items"].items():
        tip=expected["refs"][name]
        if name!=grant["runner_branch"]:
            require(stage.git("rev-parse",tip+"^{tree}").decode().strip()==grant["trees"][name],"Target tree mismatch: "+name)
        for path in item["paths"]:
            require(stage.git("cat-file","-t",tip+":"+path).decode().strip()=="blob","Evidence path unavailable")
        if item.get("run"):
            run=api("repos/"+repo+"/actions/runs/"+str(item["run"]))
            want=grant["prior_runner"] if name==grant["runner_branch"] else tip
            require(run["head_sha"]==want and run["status"]=="completed","Historical CI binding mismatch")
            failure=name in ("Provenistem","review/provenistem-032-legacy-qualified")
            require(run["conclusion"]==("failure" if failure else "success"),"Historical CI conclusion mismatch")
    print("ARCH_EVIDENCE_PREFLIGHT",len(grant["items"]),"branches; exact source, evidence paths, runs and inventory verified",flush=True)
    client=storage.GitHubReadClient(repo,grant["provider_id"],token=os.environ["GH_TOKEN"])
    require(client.identity()["owner"]["id"]==grant["owner_id"],"Provider owner mismatch")
    binding={"provider_id":grant["provider_id"],"repository":repo,"actor":actor,"authorization":grant["authorization"]}
    def request_expected(op,head,bid,tip,at,payload,state):
        return {**binding,"operation":op,"required_role":core.AUTHORITY_OPERATIONS[op],"repository_id":state["manifest.json"]["id"],"expected_head":head,"branch_id":bid,"expected_tip":tip,"recorded_at":at,"payload_digest":core.library_digest(payload)}
    def delegate(approve,op):
        return storage.workflow_authority_verifier(client,workflow_path=grant["workflow"],head_sha=run_sha,head_branch=grant["runner_branch"],run_id=int(run_id),run_attempt=1,event="push",actor=actor,operations={op},approve=approve)
    def exact(request,wanted,suffix):
        require(request==wanted,"Exact delegated request mismatch")
        require(inventory(url)==expected,"Host inventory changed during isolated staging")
        return {"request":wanted,"allowed":True,"reference":reference+"; "+suffix}
    # The runner ref changed since installation. Collect a fresh complete observation
    # before decisions. All non-system target decisions bind the exact observed tip.
    sysrow=next(r for _,r in core.entries(state,"branches/records/") if r["system_branch"])
    snapshot=storage.collect_bare_observation(stage,provider_id=grant["provider_id"],repository=repo,expected_head=original,include_activity=True)
    at=core.now()
    payload={"snapshot":snapshot,"inventory":expected,"policy":state["config/policy.json"]}
    wanted=request_expected("manual_observation",original,sysrow["id"],original,at,payload,state)
    obs=storage.refresh_observation(stage,expected_head=original,provider_id=grant["provider_id"],repository=repo,snapshot=snapshot,recorded_at=at,authorization=grant["authorization"],actor=actor,verifier=delegate(lambda r:exact(r,wanted,"fresh inventory"),"manual_observation"))
    require(obs["status"]=="verified","Refresh failed")
    def state_now():
        return storage.load_tree(stage.tree(stage.head()))
    state=state_now()
    records={r["name"]:r for _,r in core.entries(state,"branches/records/")}
    require({n:r["tip"] for n,r in records.items()}==expected["refs"],"Refresh inventory mismatch")
    def pathref(tip,path):
        return f"https://github.com/{repo}/blob/{tip}/{path}"
    def evidence(rev,ref,stamp,kind="host_evidence"):
        return {"source":"GitHub LFVM exact revision" if kind=="host_evidence" else actor,"reference":ref,"revision":rev,"kind":kind,"recorded_at":stamp}
    def branch_evidence(name,item,tip,stamp):
        out=[evidence(tip,pathref(tip,p),stamp) for p in item["paths"]]
        if item.get("run"):
            out.append(evidence(tip,f"https://github.com/{repo}/actions/runs/{item['run']}",stamp))
        if name==grant["runner_branch"]:
            out.append(evidence(tip,reference,stamp,"owner_declaration"))
        return out
    operation_ids=[]
    def publish(op,decision,name):
        current_state=state_now()
        head=stage.head(); inv=storage.inventory_heads(stage)
        row=records[name]; tip=inv["refs"][name]
        first=request_expected(op,head,row["id"],tip,decision["recorded_at"],decision,current_state)
        approved_first=False
        def approve(req):
            nonlocal approved_first
            if not approved_first:
                grant_result=exact(req,first,name+" "+op+" exact intent")
                approved_first=True
                return grant_result
            # Recheck the actual durable intent and independently bind the payload
            # to the original exact grant, target, expected inventory and new head.
            intent_head=stage.head()
            intent_state=state_now()
            qs=[q for _,q in core.entries(intent_state,"operations/requests/") if q["expected_head"]==head]
            require(len(qs)==1,"Unique intent unavailable")
            q=qs[0]
            require(q["branch_id"]==row["id"] and q["operation"]==op and q["payload_digest"]==core.library_digest(decision)
                    and q["expected_tip"]==tip and q["expected_refs"]==inv["refs"] and q["actor"]==actor and q["authorization"]==grant["authorization"],"Intent binding mismatch")
            require(stage.git("rev-list","--parents","-n","1",intent_head).decode().split()==[intent_head,head],"Unexpected intent ancestry")
            require(core.instant(decision["recorded_at"])<=core.instant(req["recorded_at"])<=core.instant(core.now()),"Invalid recheck time")
            second=request_expected(op,intent_head,row["id"],tip,req["recorded_at"],{"request":q,"original_payload":decision},intent_state)
            return exact(req,second,name+" "+op+" exact recheck")
        out=storage.publish_receipted_metadata(stage,operation=op,verifier=delegate(approve,op),**decision)
        require(out["status"]=="verified","Native metadata publication failed or unresolved: "+name+" "+op)
        operation_ids.append(out["request_id"])
        print("ARCH_METADATA",op,name,out["request_id"],out["candidate"],flush=True)
    # Only ordinary classifications. Never invoke a retirement, rename, release
    # or reinstatement. System branch lifecycle is expressly excluded by native API.
    for name,item in grant["items"].items():
        if item["changes"] is None: continue
        row=records[name]; tip=row["tip"]; at=core.now()
        tree=stage.git("rev-parse",tip+"^{tree}").decode().strip()
        decision={**binding,"expected_head":stage.head(),"branch_id":row["id"],"expected_tip":tip,"expected_tree":tree,"expected_previous":None,"kind":"classification","changes":item["changes"],"reason":item["reason"],"evidence":branch_evidence(name,item,tip,at),"recorded_at":at}
        publish("lifecycle_decision",decision,name)
    for name,item in grant["items"].items():
        row=records[name]; tip=row["tip"]; at=core.now(); head=stage.head()
        scope=item.get("scope")
        if scope:
            roots=stage.git("rev-list","--max-parents=0",tip).decode().split()
            require(len(roots)==1,"Ambiguous scope base")
            ev=branch_evidence(name,item,tip,at)
            relationships=[]
            if scope.get("depends"):
                relationships=[{"branch_id":records[scope["depends"]]["id"],"kind":"depends_on","evidence":evidence(tip,pathref(tip,"TEMPLATE-CONTRACT.md"),at)}]
            scopes=[{"base":roots[0],"head":tip,"description":scope["description"],"integration":"Unintegrated","work_condition":scope["condition"],"release_condition":"Unreleased","release_evidence":ev,"context_evidence":ev,"blockers":scope["blockers"],"next_context":scope["next"],"relationships":relationships}]
            membership="Participating"; basis="current_work"
        else:
            scopes=[]; membership="Not Participating"; basis="excluded"
        decision={**binding,"expected_head":head,"branch_id":row["id"],"expected_tip":tip,"expected_previous":None,"membership":membership,"scopes":scopes,"basis":basis,"reason":item["reason"],"evidence":[evidence(head,pathref(head,"branches/records/"+row["id"]+".json"),at),evidence(head,reference+"; exact owner-authorized membership decision for "+name,at,"owner_declaration")],"recorded_at":at}
        publish("workspace_decision",decision,name)
    final_head=stage.head()
    final_inventory=storage.inventory_heads(stage)
    require(final_inventory=={"default_branch":expected["default_branch"],"refs":{**expected["refs"],"A.R.C.H":final_head}},"Isolated unrelated ref drift")
    def verify_all(store,head,inv):
        result=storage.verify_consumer(store,provider_id=grant["provider_id"],repository=repo,expected_head=head,expected_inventory=inv,source_revision=source,package=package,blobs=grant["blobs"],as_of=core.now())
        require(result["status"]=="verified" and not result["observation_required"] and result["operational_health"]["pending_operations"]==0,"Consumer verify failure")
        final_state=storage.load_tree(store.tree(head))
        rows={r["name"]:r for _,r in core.entries(final_state,"branches/records/")}
        for name,item in grant["items"].items():
            if item["changes"] is not None: require(core.classifications(rows[name])==item["changes"],"Classification mismatch "+name)
        members=core.latest_memberships(final_state)
        require(len(members)==len(grant["items"]),"Missing explicit memberships")
        for name,item in grant["items"].items():
            require(members[rows[name]["id"]]["state"]==("Participating" if item.get("scope") else "Not Participating"),"Membership mismatch "+name)
        index=core.strict_json(store.tree(head)["views/workspace-index.json"])
        require({row["name"] for row in index["participating"]}=={n for n,i in grant["items"].items() if i.get("scope")},"Effective participation mismatch")
        require(not index["unresolved"] and len(index["not_participating"])==10,"Unexpected unresolved membership")
        require(len(operation_ids)==25 and len(set(operation_ids))==25,"Missing operation receipts")
        for opid in operation_ids:
            require(storage.verify_metadata_receipt(store,expected_head=head,request_id=opid)["status"]=="verified","Receipt verification failed")
        require(all(store.tree(head)[p]==v for p,v in orig_files.items() if p.startswith(("history/events/","observations/runs/"))),"Prior historical evidence changed")
        return result
    print("ARCH_STAGED",final_head,"25 exact decisions, verifying receipts and both views",flush=True)
    verify_all(stage,final_head,final_inventory)
    # All metadata operations are complete and durably receipted before one
    # non-force canonical publication. No project ref is changed by this push.
    require(inventory(url)==expected,"Remote inventory drift before publication")
    subprocess.run(["gh","auth","setup-git"],check=True)
    os.environ["GIT_TERMINAL_PROMPT"]="0"
    git("--git-dir="+str(stage.directory),"push",url,final_head+":refs/heads/A.R.C.H")
    require(inventory(url)==final_inventory,"Publication unresolved; inspect remote, do not retry")
    readback=fresh_clone(url,root/"verified.git",final_inventory)
    result=verify_all(readback,final_head,final_inventory)
    print("ARCH_RECONCILIATION_FINAL",json.dumps({"head":final_head,"initial_head":original,"classifications":12,"system_excluded":1,"memberships":13,"participating":3,"not_participating":10,"verified_receipts":len(operation_ids),"unrelated_refs_unchanged":12,"native_verification":result}),flush=True)

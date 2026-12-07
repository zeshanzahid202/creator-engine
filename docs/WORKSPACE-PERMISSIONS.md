# UniEraX Creator Engine — Workspace RBAC & Permissions Matrix
**Phase 02 Access Control Specification**

## 1. Role Hierarchy Overview

UniEraX implements a hierarchical Role-Based Access Control (RBAC) system within each workspace container:

$$\text{Owner} \succ \text{Admin} \succ \text{Editor} \succ \text{Reviewer} \succ \text{Viewer}$$

1. **Owner:** Creator or agency lead with ultimate ownership over the workspace, billing, tenant destruction, and member role assignment.
2. **Admin:** Production manager who can invite team members, configure brand kits, manage folders, and delete content.
3. **Editor:** Video editor or content producer who creates projects, edits timelines, queues AI clipping jobs, and triggers video rendering.
4. **Reviewer:** Client or stakeholder who can inspect timelines, review candidate clips, leave feedback, and approve exports without editing capabilities.
5. **Viewer:** Read-only collaborator who can stream exported video files and inspect public preview links.

---

## 2. Granular Permissions Matrix

| Domain Action | Owner | Admin | Editor | Reviewer | Viewer |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Workspace Governance** | | | | | |
| Delete Workspace | **YES** | NO | NO | NO | NO |
| Transfer Workspace Ownership | **YES** | NO | NO | NO | NO |
| Change Workspace Plan / Billing | **YES** | NO | NO | NO | NO |
| Update Workspace Settings & Name | **YES** | **YES** | NO | NO | NO |
| **Team Management** | | | | | |
| Invite Workspace Members | **YES** | **YES** | NO | NO | NO |
| Remove Members / Change Roles | **YES** | **YES** | NO | NO | NO |
| View Member List | **YES** | **YES** | **YES** | **YES** | **YES** |
| **Project Management** | | | | | |
| Create New Projects | **YES** | **YES** | **YES** | NO | NO |
| Edit Project Metadata & Settings | **YES** | **YES** | **YES** | NO | NO |
| Delete Projects | **YES** | **YES** | NO | NO | NO |
| View / Search Projects | **YES** | **YES** | **YES** | **YES** | **YES** |
| **Media & Asset Management** | | | | | |
| Upload / Ingest Media Assets | **YES** | **YES** | **YES** | NO | NO |
| Affirm Content Rights & Licensing | **YES** | **YES** | **YES** | NO | NO |
| Delete Media Assets | **YES** | **YES** | NO | NO | NO |
| Download Media Masters | **YES** | **YES** | **YES** | **YES** | NO |
| **AI Processing & Clipping** | | | | | |
| Queue Faster-Whisper Transcription | **YES** | **YES** | **YES** | NO | NO |
| Run PySceneDetect Cut Analysis | **YES** | **YES** | **YES** | NO | NO |
| Execute MediaPipe Smart Reframe | **YES** | **YES** | **YES** | NO | NO |
| Generate AI Short Candidates | **YES** | **YES** | **YES** | NO | NO |
| Cancel Running AI Jobs | **YES** | **YES** | **YES** | NO | NO |
| **Editing & Timeline** | | | | | |
| Mutate Multi-Track Timelines | **YES** | **YES** | **YES** | NO | NO |
| Create / Edit Animated Captions | **YES** | **YES** | **YES** | NO | NO |
| Submit Timeline Approvals | **YES** | **YES** | **YES** | **YES** | NO |
| Queue Render Jobs / Final Exports | **YES** | **YES** | **YES** | NO | NO |
| Stream / Download Final Exports | **YES** | **YES** | **YES** | **YES** | **YES** |
| **Auditing & Governance** | | | | | |
| View Live Usage & Metering | **YES** | **YES** | **YES** | NO | NO |
| Access Compliance Audit Trail | **YES** | **YES** | NO | NO | NO |

---

## 3. Enforcement Implementation

Enforcement is validated at both the database level (Supabase Row Level Security) and the API gateway layer via FastAPI dependency injection:

```python
# apps/api/app/core/dependencies.py
def require_workspace_permission(required_role: str):
    async def dependency(
        workspace_id: UUID,
        current_user: TokenPayload = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
    ):
        role = await get_user_workspace_role(current_user.sub, workspace_id, db)
        if not role:
            raise HTTPException(status_code=403, detail="Access denied: Not a member of this workspace")
        
        hierarchy = {"owner": 4, "admin": 3, "editor": 2, "reviewer": 1, "viewer": 0}
        if hierarchy.get(role, -1) < hierarchy.get(required_role, 99):
            raise HTTPException(
                status_code=403,
                detail=f"Action requires minimum '{required_role}' role (user has '{role}')"
            )
        return role
    return dependency
```

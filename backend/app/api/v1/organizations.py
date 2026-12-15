"""Organization management API endpoints.

Handles CRUD operations for organizations, memberships, and role-scoped access.
All endpoints enforce tenant isolation and RBAC.
"""

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user, require_roles
from app.dependencies.database import get_db
from app.models.user import User, UserRole
from app.repositories.organization_repository import (
    MembershipRepository,
    OrganizationRepository,
)
from app.repositories.user_repository import UserRepository
from app.schemas.organization import (
    MembershipCreate,
    MembershipResponse,
    MembershipUpdate,
    OrganizationCreate,
    OrganizationResponse,
    OrganizationUpdate,
)
from app.schemas.user import UserResponse

router = APIRouter(prefix="/organizations", tags=["Organizations"])

org_repo = OrganizationRepository()
membership_repo = MembershipRepository()
user_repo = UserRepository()


def _serialize_org(db: Session, org) -> OrganizationResponse:
    return OrganizationResponse(
        id=org.id,
        name=org.name,
        type=org.type,
        domain=org.domain,
        is_verified=org.is_verified,
        member_count=org_repo.get_member_count(db, org.id),
        created_at=org.created_at,
        updated_at=org.updated_at,
    )


@router.post("/", response_model=OrganizationResponse, status_code=201)
def create_organization(
    data: OrganizationCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    """Create a new organization. Admins only."""
    existing = org_repo.get_by_name(db, data.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Organization with name '{data.name}' already exists",
        )

    organization = org_repo.create(db, data.model_dump())
    return _serialize_org(db, organization)


@router.get("/", response_model=list[OrganizationResponse])
def list_organizations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List organizations the user has access to."""
    organizations = org_repo.get_by_user(db, current_user.id)
    return [_serialize_org(db, org) for org in organizations]


@router.get("/{org_id}", response_model=OrganizationResponse)
def get_organization(
    org_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a specific organization by ID."""
    organization = org_repo.get_by_id(db, org_id)
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Organization with id {org_id} not found",
        )

    membership = membership_repo.get_by_organization_user(db, org_id, current_user.id)
    is_direct_member = current_user.organization_id == org_id
    if not membership and not is_direct_member and current_user.role != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this organization",
        )

    return _serialize_org(db, organization)


@router.patch("/{org_id}", response_model=OrganizationResponse)
def update_organization(
    org_id: int,
    data: OrganizationUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    """Update an organization. Admins only."""
    organization = org_repo.get_by_id(db, org_id)
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Organization with id {org_id} not found",
        )

    updated = org_repo.update(db, organization, data.model_dump(exclude_unset=True))
    return _serialize_org(db, updated)


@router.delete("/{org_id}", status_code=204)
def delete_organization(
    org_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    """Delete an organization. Admins only."""
    organization = org_repo.get_by_id(db, org_id)
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Organization with id {org_id} not found",
        )

    org_repo.delete(db, organization)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{org_id}/memberships", response_model=MembershipResponse, status_code=201)
def create_membership(
    org_id: int,
    data: MembershipCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    """Add a user to an organization membership. Admins only."""
    org = org_repo.get_by_id(db, org_id)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Organization with id {org_id} not found",
        )

    existing = membership_repo.get_by_organization_user(db, org_id, data.user_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"User {data.user_id} is already a member of organization {org_id}",
        )

    user = user_repo.get_by_id(db, data.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {data.user_id} not found",
        )

    membership = membership_repo.create(db, org_id, data.user_id, data.role)
    if user.organization_id is None:
        user.organization_id = org_id
        user_repo.update(db, user)
    return membership


@router.get("/{org_id}/memberships", response_model=list[MembershipResponse])
def list_memberships(
    org_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all memberships for an organization."""
    org = org_repo.get_by_id(db, org_id)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Organization with id {org_id} not found",
        )

    if current_user.role != UserRole.ADMIN.value:
        membership = membership_repo.get_by_organization_user(db, org_id, current_user.id)
        if not membership:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not a member of this organization",
            )
        return [membership]

    return membership_repo.get_by_organization(db, org_id)


@router.patch("/{org_id}/memberships/{membership_id}", response_model=MembershipResponse)
def update_membership(
    org_id: int,
    membership_id: int,
    data: MembershipUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    """Update a membership role. Admins only."""
    membership = membership_repo.get_by_id(db, membership_id)
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Membership with id {membership_id} not found",
        )
    if membership.organization_id != org_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Membership does not belong to the specified organization",
        )
    return membership_repo.update(db, membership, data.role)


@router.delete("/{org_id}/memberships/{membership_id}", status_code=204)
def delete_membership(
    org_id: int,
    membership_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    """Remove a user from an organization. Admins only."""
    membership = membership_repo.get_by_id(db, membership_id)
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Membership with id {membership_id} not found",
        )
    if membership.organization_id != org_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Membership does not belong to the specified organization",
        )

    membership_repo.delete(db, membership)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{org_id}/members", response_model=list[UserResponse])
def list_organization_members(
    org_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all members of an organization. Admins only."""
    if current_user.role != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only organization admins can list all members",
        )

    return user_repo.get_by_organization(db, org_id)

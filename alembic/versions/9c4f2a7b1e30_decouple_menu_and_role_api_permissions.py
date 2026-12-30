"""decouple menu and role api permissions

Revision ID: 9c4f2a7b1e30
Revises: 5f8204558d37
Create Date: 2026-12-30 14:20:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9c4f2a7b1e30'
down_revision: Union[str, Sequence[str], None] = '5f8204558d37'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # 1. menus 表移除 permission_id，菜单/按钮仅控制前端显隐
    op.drop_column('menus', 'permission_id')

    # 2. permissions 表新增 group 与 method，改为 (method, path) 联合唯一约束
    op.add_column(
        'permissions',
        sa.Column('group', sa.String(length=50), nullable=False, server_default='默认分组'),
    )
    op.add_column(
        'permissions',
        sa.Column('method', sa.String(length=16), nullable=False, server_default='POST'),
    )
    op.drop_index('path', table_name='permissions')
    op.create_unique_constraint(
        'uq_permissions_method_path', 'permissions', ['method', 'path']
    )

    # 3. 新增 roles_permissions 关联表（基于 method + path 绑定）
    op.create_table(
        'roles_permissions',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.Column('role_id', sa.Integer(), nullable=False),
        sa.Column(
            'permission_method',
            sa.String(length=16),
            nullable=False,
            server_default='POST',
        ),
        sa.Column('permission_path', sa.String(length=200), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint(
            'role_id',
            'permission_method',
            'permission_path',
            name='uq_roles_permissions_role_method_path',
        ),
    )
    op.create_index(
        'idx_roles_permissions_role_id', 'roles_permissions', ['role_id'], unique=False
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index('idx_roles_permissions_role_id', table_name='roles_permissions')
    op.drop_table('roles_permissions')

    op.drop_constraint('uq_permissions_method_path', 'permissions', type_='unique')
    op.create_index('path', 'permissions', ['path'], unique=True)
    op.drop_column('permissions', 'method')
    op.drop_column('permissions', 'group')

    op.add_column('menus', sa.Column('permission_id', sa.Integer(), nullable=True))

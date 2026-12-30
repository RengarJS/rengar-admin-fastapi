/*
 Rengar Admin 初始化数据库脚本（菜单仅控制前端显隐，角色通过 method + path 绑定后端接口权限）
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for menus
-- ----------------------------
DROP TABLE IF EXISTS `menus`;
CREATE TABLE `menus` (
  `id` int NOT NULL AUTO_INCREMENT,
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  `name` varchar(50) NOT NULL,
  `sort` int NOT NULL,
  `status` enum('disabled','enabled') NOT NULL,
  `type` enum('menu','button') NOT NULL,
  `parent_id` int NOT NULL,
  `code` varchar(50) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`)
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- ----------------------------
-- Records of menus
-- ----------------------------
BEGIN;
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (1, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '系统设置', 1, 'enabled', 'menu', 0, 'menu0001');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (2, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '菜单设置', 1, 'enabled', 'menu', 1, 'menu0002');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (3, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '角色管理', 2, 'enabled', 'menu', 1, 'menu0003');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (4, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '用户管理', 3, 'enabled', 'menu', 1, 'menu0004');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (5, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '权限管理', 4, 'enabled', 'menu', 1, 'menu0005');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (6, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '角色列表', 1, 'enabled', 'menu', 3, 'menu0006');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (7, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '角色配置', 2, 'enabled', 'menu', 3, 'menu0007');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (8, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '添加顶级菜单', 1, 'enabled', 'button', 2, 'btn0001');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (9, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '添加子菜单', 2, 'enabled', 'button', 2, 'btn0002');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (10, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '删除菜单', 3, 'enabled', 'button', 2, 'btn0003');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (11, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '编辑菜单', 4, 'enabled', 'button', 2, 'btn0004');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (12, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '添加按钮', 6, 'enabled', 'button', 2, 'btn0006');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (13, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '编辑按钮', 7, 'enabled', 'button', 2, 'btn0007');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (14, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '删除按钮', 8, 'enabled', 'button', 2, 'btn0008');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (15, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '新增角色', 1, 'enabled', 'button', 6, 'btn0011');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (16, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '编辑角色', 2, 'enabled', 'button', 6, 'btn0012');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (17, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '删除角色', 3, 'enabled', 'button', 6, 'btn0013');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (18, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '保存角色配置', 1, 'enabled', 'button', 7, 'btn0014');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (19, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '新增用户', 1, 'enabled', 'button', 4, 'btn0016');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (20, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '编辑用户', 2, 'enabled', 'button', 4, 'btn0017');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (21, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '删除用户', 3, 'enabled', 'button', 4, 'btn0018');
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`) VALUES (22, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '修改用户密码', 4, 'enabled', 'button', 4, 'btn0019');
COMMIT;

-- ----------------------------
-- Table structure for permissions
-- ----------------------------
DROP TABLE IF EXISTS `permissions`;
CREATE TABLE `permissions` (
  `id` int NOT NULL AUTO_INCREMENT,
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  `name` varchar(50) NOT NULL,
  `group` varchar(50) NOT NULL DEFAULT '默认分组',
  `method` varchar(16) NOT NULL DEFAULT 'POST',
  `path` varchar(200) NOT NULL,
  `status` enum('disabled','enabled') NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_permissions_method_path` (`method`, `path`)
) ENGINE=InnoDB AUTO_INCREMENT=30 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- ----------------------------
-- Records of permissions
-- ----------------------------
BEGIN;
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (1, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '新增用户', '用户', 'POST', '/user/add', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (2, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '用户列表', '用户', 'POST', '/user/list/page', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (3, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '用户详情', '用户', 'POST', '/user/detail', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (4, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '更新用户', '用户', 'POST', '/user/edit', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (5, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '修改密码', '用户', 'POST', '/user/password', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (6, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '删除用户', '用户', 'POST', '/user/delete', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (7, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '新增角色', '角色', 'POST', '/role/add', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (8, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '角色列表', '角色', 'POST', '/role/list/page', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (9, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '获取已启用角色列表', '角色', 'POST', '/role/list/enabled', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (10, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '角色配置菜单', '角色', 'POST', '/role/config', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (11, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '获取角色配置详情', '角色', 'POST', '/role/config/detail', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (12, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '角色配置接口权限', '角色', 'POST', '/role/api/config', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (13, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '获取角色接口权限配置详情', '角色', 'POST', '/role/api/config/detail', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (14, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '角色详情', '角色', 'POST', '/role/detail', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (15, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '更新角色', '角色', 'POST', '/role/edit', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (16, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '删除角色', '角色', 'POST', '/role/delete', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (17, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '新增菜单', '菜单', 'POST', '/menu/add', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (18, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '菜单树', '菜单', 'POST', '/menu/tree', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (19, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '更新菜单', '菜单', 'POST', '/menu/edit', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (20, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '菜单详情', '菜单', 'POST', '/menu/detail', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (21, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '删除菜单', '菜单', 'POST', '/menu/delete', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (22, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '根据菜单ID查询子按钮', '菜单', 'POST', '/menu/button/list', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (23, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '获取已启用的菜单按钮树', '菜单', 'POST', '/menu/button/tree/enabled', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (24, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '新增权限', '权限', 'POST', '/permission/add', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (25, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '权限列表', '权限', 'POST', '/permission/list/page', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (26, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '权限详情', '权限', 'POST', '/permission/detail', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (27, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '更新权限', '权限', 'POST', '/permission/edit', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (28, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '删除权限', '权限', 'POST', '/permission/delete', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `group`, `method`, `path`, `status`) VALUES (29, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '获取启用的权限', '权限', 'POST', '/permission/list/enabled', 'enabled');
COMMIT;

-- ----------------------------
-- Table structure for roles
-- ----------------------------
DROP TABLE IF EXISTS `roles`;
CREATE TABLE `roles` (
  `id` int NOT NULL AUTO_INCREMENT,
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  `name` varchar(20) NOT NULL,
  `status` enum('disabled','enabled') NOT NULL,
  `sort` int NOT NULL,
  `is_admin` tinyint(1) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- ----------------------------
-- Records of roles
-- ----------------------------
BEGIN;
INSERT INTO `roles` (`id`, `created_at`, `updated_at`, `name`, `status`, `sort`, `is_admin`) VALUES (1, '2026-12-10 09:04:10', '2026-12-10 09:04:10', '超级管理员', 'enabled', 1, 1);
COMMIT;

-- ----------------------------
-- Table structure for roles_menus
-- ----------------------------
DROP TABLE IF EXISTS `roles_menus`;
CREATE TABLE `roles_menus` (
  `id` int NOT NULL AUTO_INCREMENT,
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  `role_id` int NOT NULL,
  `menu_id` int NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- ----------------------------
-- Table structure for roles_permissions
-- ----------------------------
DROP TABLE IF EXISTS `roles_permissions`;
CREATE TABLE `roles_permissions` (
  `id` int NOT NULL AUTO_INCREMENT,
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  `role_id` int NOT NULL,
  `permission_method` varchar(16) NOT NULL DEFAULT 'POST',
  `permission_path` varchar(200) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_roles_permissions_role_method_path` (`role_id`, `permission_method`, `permission_path`),
  KEY `idx_roles_permissions_role_id` (`role_id`)
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- ----------------------------
-- Table structure for users
-- ----------------------------
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  `username` varchar(20) NOT NULL,
  `password` varchar(128) NOT NULL,
  `status` enum('disabled','enabled') NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- ----------------------------
-- Records of users
-- ----------------------------
BEGIN;
INSERT INTO `users` (`id`, `created_at`, `updated_at`, `username`, `password`, `status`) VALUES (1, '2026-12-10 09:04:11', '2026-12-10 09:04:11', 'admin', '$2b$12$dvRnlyF8w77t6Ns0dC7kOuDYKCKtEvZI/PG991W8G5Jlfh37fIOzy', 'enabled');
COMMIT;

-- ----------------------------
-- Table structure for users_roles
-- ----------------------------
DROP TABLE IF EXISTS `users_roles`;
CREATE TABLE `users_roles` (
  `id` int NOT NULL AUTO_INCREMENT,
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  `user_id` int NOT NULL,
  `role_id` int NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- ----------------------------
-- Records of users_roles
-- ----------------------------
BEGIN;
INSERT INTO `users_roles` (`id`, `created_at`, `updated_at`, `user_id`, `role_id`) VALUES (1, '2026-12-10 09:04:11', '2026-12-10 09:04:11', 1, 1);
COMMIT;

SET FOREIGN_KEY_CHECKS = 1;

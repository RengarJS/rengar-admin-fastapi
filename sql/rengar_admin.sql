/*
 Navicat Premium Dump SQL

 Source Server         : 本机
 Source Server Type    : MySQL
 Source Server Version : 80407 (8.4.7)
 Source Host           : localhost:3306
 Source Schema         : rengar_admin

 Target Server Type    : MySQL
 Target Server Version : 80407 (8.4.7)
 File Encoding         : 65001

 Date: 24/12/2026 16:13:16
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
  `permission_id` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`)
) ENGINE=InnoDB AUTO_INCREMENT=46 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- ----------------------------
-- Records of menus
-- ----------------------------
BEGIN;
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (1, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '系统设置', 1, 'enabled', 'menu', 0, 'menu0001', NULL);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (2, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '菜单设置', 1, 'enabled', 'menu', 1, 'menu0002', 20);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (3, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '角色管理', 2, 'enabled', 'menu', 1, 'menu0003', NULL);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (4, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '用户管理', 3, 'enabled', 'menu', 1, 'menu0004', 6);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (5, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '权限管理', 4, 'enabled', 'menu', 1, 'menu0005', 27);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (6, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '角色列表', 1, 'enabled', 'menu', 3, 'menu0006', 12);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (7, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '角色配置', 2, 'enabled', 'menu', 3, 'menu0007', 25);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (8, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '添加顶级菜单', 1, 'enabled', 'button', 2, 'btn0001', 19);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (9, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '添加子菜单', 2, 'enabled', 'button', 2, 'btn0002', 19);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (10, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '删除菜单', 3, 'enabled', 'button', 2, 'btn0003', 23);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (11, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '编辑菜单', 4, 'enabled', 'button', 2, 'btn0004', 21);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (12, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '添加按钮', 6, 'enabled', 'button', 2, 'btn0006', 19);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (13, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '编辑按钮', 7, 'enabled', 'button', 2, 'btn0007', 21);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (14, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '删除按钮', 8, 'enabled', 'button', 2, 'btn0008', 23);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (15, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '新增角色', 1, 'enabled', 'button', 6, 'btn0011', 11);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (16, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '编辑角色', 2, 'enabled', 'button', 6, 'btn0012', 17);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (17, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '删除角色', 3, 'enabled', 'button', 6, 'btn0013', 18);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (18, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '保存角色配置', 1, 'enabled', 'button', 7, 'btn0014', 14);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (19, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '新增用户', 1, 'enabled', 'button', 4, 'btn0016', 5);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (20, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '编辑用户', 2, 'enabled', 'button', 4, 'btn0017', 8);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (21, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '删除用户', 3, 'enabled', 'button', 4, 'btn0018', 10);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (22, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '修改用户密码', 4, 'enabled', 'button', 4, 'btn0019', 9);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (23, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '查看菜单详情', 20, 'enabled', 'button', 2, 'btn0020', 22);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (24, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '查看菜单按钮', 21, 'enabled', 'button', 2, 'btn0021', 24);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (25, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '查看可用权限', 22, 'enabled', 'button', 2, 'btn0022', 31);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (26, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '查看角色配置', 23, 'enabled', 'button', 7, 'btn0023', 15);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (27, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '查看可用角色', 24, 'enabled', 'button', 4, 'btn0024', 13);
INSERT INTO `menus` (`id`, `created_at`, `updated_at`, `name`, `sort`, `status`, `type`, `parent_id`, `code`, `permission_id`) VALUES (28, '2026-12-10 09:07:08', '2026-12-10 09:07:08', '查看用户详情', 25, 'enabled', 'button', 4, 'btn0025', 7);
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
  `path` varchar(200) NOT NULL,
  `status` enum('disabled','enabled') NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `path` (`path`)
) ENGINE=InnoDB AUTO_INCREMENT=47 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- ----------------------------
-- Records of permissions
-- ----------------------------
BEGIN;
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (1, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '用户登录', '/auth/login', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (2, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '根据token获取用户详情', '/auth/detail', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (3, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '用户登出', '/auth/logout', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (4, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '修改当前用户密码', '/auth/password', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (5, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '新增用户', '/user/add', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (6, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '用户列表', '/user/list/page', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (7, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '用户详情', '/user/detail', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (8, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '更新用户', '/user/edit', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (9, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '修改密码', '/user/password', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (10, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '删除用户', '/user/delete', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (11, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '新增角色', '/role/add', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (12, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '角色列表', '/role/list/page', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (13, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '获取已启用角色列表', '/role/list/enabled', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (14, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '角色配置菜单', '/role/config', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (15, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '获取角色配置详情', '/role/config/detail', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (16, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '角色详情', '/role/detail', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (17, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '更新角色', '/role/edit', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (18, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '删除角色', '/role/delete', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (19, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '新增菜单', '/menu/add', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (20, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '菜单树', '/menu/tree', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (21, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '更新菜单', '/menu/edit', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (22, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '菜单详情', '/menu/detail', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (23, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '删除菜单', '/menu/delete', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (24, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '根据菜单ID查询子按钮', '/menu/button/list', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (25, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '获取已启用的菜单按钮树', '/menu/button/tree/enabled', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (26, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '新增权限', '/permission/add', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (27, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '权限列表', '/permission/list/page', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (28, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '权限详情', '/permission/detail', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (29, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '更新权限', '/permission/edit', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (30, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '删除权限', '/permission/delete', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (31, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '获取启用的权限', '/permission/list/enabled', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (32, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '生成验证码', '/captcha/generate', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (33, '2026-12-10 09:04:25', '2026-12-10 09:04:25', '验证验证码', '/captcha/verify', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (34, '2026-12-11 01:27:00', '2026-12-11 01:27:00', '新增音乐源平台', '/music-source/platform/add', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (35, '2026-12-11 01:27:00', '2026-12-11 01:27:00', '编辑音乐源平台', '/music-source/platform/edit', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (36, '2026-12-11 01:27:00', '2026-12-11 01:27:00', '删除音乐源平台', '/music-source/platform/delete', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (37, '2026-12-11 01:27:00', '2026-12-11 01:27:00', '音乐源平台详情', '/music-source/platform/detail', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (38, '2026-12-11 01:27:00', '2026-12-11 01:27:00', '音乐源平台列表', '/music-source/platform/list/page', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (39, '2026-12-11 01:27:00', '2026-12-11 01:27:00', '新增音乐源 Key', '/music-source/key/add', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (40, '2026-12-11 01:27:00', '2026-12-11 01:27:00', '编辑音乐源 Key', '/music-source/key/edit', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (41, '2026-12-11 01:27:00', '2026-12-11 01:27:00', '删除音乐源 Key', '/music-source/key/delete', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (42, '2026-12-11 01:27:00', '2026-12-11 01:27:00', '音乐源 Key 详情', '/music-source/key/detail', 'enabled');
INSERT INTO `permissions` (`id`, `created_at`, `updated_at`, `name`, `path`, `status`) VALUES (43, '2026-12-11 01:27:00', '2026-12-11 01:27:00', '音乐源 Key 列表', '/music-source/key/list/page', 'enabled');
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
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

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
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- ----------------------------
-- Records of roles_menus
-- ----------------------------
BEGIN;
INSERT INTO `roles_menus` (`id`, `created_at`, `updated_at`, `role_id`, `menu_id`) VALUES (3, '2026-12-21 07:56:07', '2026-12-21 07:56:07', 5, 42);
INSERT INTO `roles_menus` (`id`, `created_at`, `updated_at`, `role_id`, `menu_id`) VALUES (4, '2026-12-21 07:56:07', '2026-12-21 07:56:07', 5, 43);
INSERT INTO `roles_menus` (`id`, `created_at`, `updated_at`, `role_id`, `menu_id`) VALUES (5, '2026-12-23 08:43:01', '2026-12-23 08:43:01', 7, 44);
INSERT INTO `roles_menus` (`id`, `created_at`, `updated_at`, `role_id`, `menu_id`) VALUES (6, '2026-12-23 08:43:01', '2026-12-23 08:43:01', 7, 45);
COMMIT;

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
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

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
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- ----------------------------
-- Records of users_roles
-- ----------------------------
BEGIN;
INSERT INTO `users_roles` (`id`, `created_at`, `updated_at`, `user_id`, `role_id`) VALUES (1, '2026-12-10 09:04:11', '2026-12-10 09:04:11', 1, 1);
INSERT INTO `users_roles` (`id`, `created_at`, `updated_at`, `user_id`, `role_id`) VALUES (5, '2026-12-21 07:56:07', '2026-12-21 07:56:07', 6, 5);
INSERT INTO `users_roles` (`id`, `created_at`, `updated_at`, `user_id`, `role_id`) VALUES (7, '2026-12-23 08:43:01', '2026-12-23 08:43:01', 9, 7);
COMMIT;

SET FOREIGN_KEY_CHECKS = 1;

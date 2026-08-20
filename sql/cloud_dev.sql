-- MySQL dump 10.13  Distrib 9.3.0, for macos15.2 (arm64)
--
-- Host: localhost    Database: cloud_dev
-- ------------------------------------------------------
-- Server version	9.3.0

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `account`
--

DROP TABLE IF EXISTS `account`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `account` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `account_name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `password` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `real_name` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `email` varchar(128) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `mobile` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `wx_work_id` varchar(128) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `city` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `avatar` varchar(256) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `status` smallint NOT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `last_login_at` datetime(6) DEFAULT NULL,
  `last_login_ip` char(39) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `password_changed_at` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `tenant_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `account_name` (`account_name`),
  KEY `account_tenant_id_b25ff49e_fk_tenant_id` (`tenant_id`),
  CONSTRAINT `account_tenant_id_b25ff49e_fk_tenant_id` FOREIGN KEY (`tenant_id`) REFERENCES `tenant` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `account`
--

LOCK TABLES `account` WRITE;
/*!40000 ALTER TABLE `account` DISABLE KEYS */;
INSERT INTO `account` VALUES (1,'admin','pbkdf2_sha256$600000$sHjbieCO9R2uEEzxacSg9g$QDZToHFB4eEhMyvwMESHBubGA8xaD8y/4ThR4Tki2eQ=','系统管理员','admin@example.com','13800138000','admin_wx','深圳',NULL,1,1,'2026-08-19 13:21:44.460079','127.0.0.1',NULL,'2026-08-19 13:01:05.150100','2026-08-19 13:21:21.329454',2);
/*!40000 ALTER TABLE `account` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `account_config`
--

DROP TABLE IF EXISTS `account_config`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `account_config` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `group` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `key` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `value` longtext COLLATE utf8mb4_unicode_ci,
  `name` varchar(256) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `description` varchar(512) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `type` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `options` json DEFAULT NULL,
  `is_public` tinyint(1) NOT NULL,
  `sort_order` int NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `account_config_group_key_9b7f5c17_uniq` (`group`,`key`),
  KEY `account_config_group_1920934d` (`group`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `account_config`
--

LOCK TABLES `account_config` WRITE;
/*!40000 ALTER TABLE `account_config` DISABLE KEYS */;
INSERT INTO `account_config` VALUES (1,'system','site_name','Cloud 运维管理平台','站点名称',NULL,'string',NULL,1,0,'2026-08-19 13:20:23.170636','2026-08-19 13:20:23.170639');
/*!40000 ALTER TABLE `account_config` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `account_operation_log`
--

DROP TABLE IF EXISTS `account_operation_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `account_operation_log` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `account_name` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `module` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `action` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `target_type` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `target_id` varchar(128) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `target_name` varchar(256) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `method` varchar(16) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `url` varchar(512) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `params` json DEFAULT NULL,
  `ip` char(39) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `user_agent` varchar(512) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `result` varchar(16) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `error_msg` longtext COLLATE utf8mb4_unicode_ci,
  `duration_ms` int DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `account_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `account_ope_module_7a9132_idx` (`module`,`action`),
  KEY `account_ope_target__6de2d3_idx` (`target_type`,`target_id`),
  KEY `account_operation_log_account_id_112125e8_fk_account_id` (`account_id`),
  KEY `account_operation_log_created_at_7c4ebf51` (`created_at`),
  CONSTRAINT `account_operation_log_account_id_112125e8_fk_account_id` FOREIGN KEY (`account_id`) REFERENCES `account` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `account_operation_log`
--

LOCK TABLES `account_operation_log` WRITE;
/*!40000 ALTER TABLE `account_operation_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `account_operation_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `account_role`
--

DROP TABLE IF EXISTS `account_role`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `account_role` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_at` datetime(6) NOT NULL,
  `account_id` bigint NOT NULL,
  `role_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `account_role_account_id_role_id_d65ca185_uniq` (`account_id`,`role_id`),
  KEY `account_role_role_id_38a9cd9f_fk_role_id` (`role_id`),
  CONSTRAINT `account_role_account_id_8562d2d2_fk_account_id` FOREIGN KEY (`account_id`) REFERENCES `account` (`id`),
  CONSTRAINT `account_role_role_id_38a9cd9f_fk_role_id` FOREIGN KEY (`role_id`) REFERENCES `role` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `account_role`
--

LOCK TABLES `account_role` WRITE;
/*!40000 ALTER TABLE `account_role` DISABLE KEYS */;
INSERT INTO `account_role` VALUES (1,'2026-08-19 13:20:23.097503',1,1);
/*!40000 ALTER TABLE `account_role` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `account_tenant_membership`
--

DROP TABLE IF EXISTS `account_tenant_membership`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `account_tenant_membership` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `is_tenant_admin` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `account_id` bigint NOT NULL,
  `tenant_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `account_tenant_membership_account_id_tenant_id_84258a9a_uniq` (`account_id`,`tenant_id`),
  KEY `account_tenant_membership_tenant_id_5c719e89_fk_tenant_id` (`tenant_id`),
  CONSTRAINT `account_tenant_membership_account_id_3d7cb128_fk_account_id` FOREIGN KEY (`account_id`) REFERENCES `account` (`id`),
  CONSTRAINT `account_tenant_membership_tenant_id_5c719e89_fk_tenant_id` FOREIGN KEY (`tenant_id`) REFERENCES `tenant` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `account_tenant_membership`
--

LOCK TABLES `account_tenant_membership` WRITE;
/*!40000 ALTER TABLE `account_tenant_membership` DISABLE KEYS */;
INSERT INTO `account_tenant_membership` VALUES (1,1,'2026-08-19 13:20:23.096045',1,2);
/*!40000 ALTER TABLE `account_tenant_membership` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `api_call_log`
--

DROP TABLE IF EXISTS `api_call_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `api_call_log` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `api_key_name` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `method` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `path` varchar(256) COLLATE utf8mb4_unicode_ci NOT NULL,
  `query_params` json DEFAULT NULL,
  `request_body` longtext COLLATE utf8mb4_unicode_ci,
  `client_ip` char(39) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `user_agent` varchar(512) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `response_code` int DEFAULT NULL,
  `response_body` longtext COLLATE utf8mb4_unicode_ci,
  `error_message` longtext COLLATE utf8mb4_unicode_ci,
  `duration_ms` int DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `api_key_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `api_call_lo_api_key_1d742e_idx` (`api_key_id`,`created_at`),
  KEY `api_call_lo_path_4b675e_idx` (`path`,`created_at`),
  KEY `api_call_lo_respons_8412d1_idx` (`response_code`,`created_at`),
  KEY `api_call_log_created_at_5f30b226` (`created_at`),
  CONSTRAINT `api_call_log_api_key_id_e673f538_fk_api_key_id` FOREIGN KEY (`api_key_id`) REFERENCES `api_key` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `api_call_log`
--

LOCK TABLES `api_call_log` WRITE;
/*!40000 ALTER TABLE `api_call_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `api_call_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `api_key`
--

DROP TABLE IF EXISTS `api_key`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `api_key` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `api_key` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `secret_key` varchar(128) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `description` varchar(256) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `allowed_ips` json DEFAULT NULL,
  `quota_per_minute` int NOT NULL,
  `status` smallint NOT NULL,
  `expire_at` datetime(6) DEFAULT NULL,
  `last_used_at` datetime(6) DEFAULT NULL,
  `created_by` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `tenant_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `api_key` (`api_key`),
  KEY `api_key_tenant_id_d31593db_fk_tenant_id` (`tenant_id`),
  CONSTRAINT `api_key_tenant_id_d31593db_fk_tenant_id` FOREIGN KEY (`tenant_id`) REFERENCES `tenant` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `api_key`
--

LOCK TABLES `api_key` WRITE;
/*!40000 ALTER TABLE `api_key` DISABLE KEYS */;
/*!40000 ALTER TABLE `api_key` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_group`
--

DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group`
--

LOCK TABLES `auth_group` WRITE;
/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_group_permissions`
--

DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group_permissions` (
  `id` int NOT NULL AUTO_INCREMENT,
  `group_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group_permissions`
--

LOCK TABLES `auth_group_permissions` WRITE;
/*!40000 ALTER TABLE `auth_group_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_permission`
--

DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `content_type_id` int NOT NULL,
  `codename` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=157 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_permission`
--

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` VALUES (1,'Can add log entry',1,'add_logentry'),(2,'Can change log entry',1,'change_logentry'),(3,'Can delete log entry',1,'delete_logentry'),(4,'Can view log entry',1,'view_logentry'),(5,'Can add permission',2,'add_permission'),(6,'Can change permission',2,'change_permission'),(7,'Can delete permission',2,'delete_permission'),(8,'Can view permission',2,'view_permission'),(9,'Can add group',3,'add_group'),(10,'Can change group',3,'change_group'),(11,'Can delete group',3,'delete_group'),(12,'Can view group',3,'view_group'),(13,'Can add content type',4,'add_contenttype'),(14,'Can change content type',4,'change_contenttype'),(15,'Can delete content type',4,'delete_contenttype'),(16,'Can view content type',4,'view_contenttype'),(17,'Can add session',5,'add_session'),(18,'Can change session',5,'change_session'),(19,'Can delete session',5,'delete_session'),(20,'Can view session',5,'view_session'),(21,'Can add django job',6,'add_djangojob'),(22,'Can change django job',6,'change_djangojob'),(23,'Can delete django job',6,'delete_djangojob'),(24,'Can view django job',6,'view_djangojob'),(25,'Can add django job execution',7,'add_djangojobexecution'),(26,'Can change django job execution',7,'change_djangojobexecution'),(27,'Can delete django job execution',7,'delete_djangojobexecution'),(28,'Can view django job execution',7,'view_djangojobexecution'),(29,'Can add 系统账户',8,'add_account'),(30,'Can change 系统账户',8,'change_account'),(31,'Can delete 系统账户',8,'delete_account'),(32,'Can view 系统账户',8,'view_account'),(33,'Can add 业务线',9,'add_businessline'),(34,'Can change 业务线',9,'change_businessline'),(35,'Can delete 业务线',9,'delete_businessline'),(36,'Can view 业务线',9,'view_businessline'),(37,'Can add SSL证书',10,'add_certificate'),(38,'Can change SSL证书',10,'change_certificate'),(39,'Can delete SSL证书',10,'delete_certificate'),(40,'Can view SSL证书',10,'view_certificate'),(41,'Can add 数据库集群',11,'add_databasecluster'),(42,'Can change 数据库集群',11,'change_databasecluster'),(43,'Can delete 数据库集群',11,'delete_databasecluster'),(44,'Can view 数据库集群',11,'view_databasecluster'),(45,'Can add 数据库实例',12,'add_databaseinstance'),(46,'Can change 数据库实例',12,'change_databaseinstance'),(47,'Can delete 数据库实例',12,'delete_databaseinstance'),(48,'Can view 数据库实例',12,'view_databaseinstance'),(49,'Can add 部门',13,'add_instancedepartment'),(50,'Can change 部门',13,'change_instancedepartment'),(51,'Can delete 部门',13,'delete_instancedepartment'),(52,'Can view 部门',13,'view_instancedepartment'),(53,'Can add 权限',14,'add_permission'),(54,'Can change 权限',14,'change_permission'),(55,'Can delete 权限',14,'delete_permission'),(56,'Can view 权限',14,'view_permission'),(57,'Can add 角色',15,'add_role'),(58,'Can change 角色',15,'change_role'),(59,'Can delete 角色',15,'delete_role'),(60,'Can view 角色',15,'view_role'),(61,'Can add 定时任务',16,'add_scheduledtask'),(62,'Can change 定时任务',16,'change_scheduledtask'),(63,'Can delete 定时任务',16,'delete_scheduledtask'),(64,'Can view 定时任务',16,'view_scheduledtask'),(65,'Can add 定时任务执行日志',17,'add_scheduledtasklog'),(66,'Can change 定时任务执行日志',17,'change_scheduledtasklog'),(67,'Can delete 定时任务执行日志',17,'delete_scheduledtasklog'),(68,'Can view 定时任务执行日志',17,'view_scheduledtasklog'),(69,'Can add HTTP服务',18,'add_service'),(70,'Can change HTTP服务',18,'change_service'),(71,'Can delete HTTP服务',18,'delete_service'),(72,'Can view HTTP服务',18,'view_service'),(73,'Can add 负责团队',19,'add_serviceteam'),(74,'Can change 负责团队',19,'change_serviceteam'),(75,'Can delete 负责团队',19,'delete_serviceteam'),(76,'Can view 负责团队',19,'view_serviceteam'),(77,'Can add 组织',20,'add_tenant'),(78,'Can change 组织',20,'change_tenant'),(79,'Can delete 组织',20,'delete_tenant'),(80,'Can view 组织',20,'view_tenant'),(81,'Can add 系统配置',21,'add_systemconfig'),(82,'Can change 系统配置',21,'change_systemconfig'),(83,'Can delete 系统配置',21,'delete_systemconfig'),(84,'Can view 系统配置',21,'view_systemconfig'),(85,'Can add 健康率统计',22,'add_servicehealthstats'),(86,'Can change 健康率统计',22,'change_servicehealthstats'),(87,'Can delete 健康率统计',22,'delete_servicehealthstats'),(88,'Can view 健康率统计',22,'view_servicehealthstats'),(89,'Can add 健康检查日志',23,'add_servicehealthlog'),(90,'Can change 健康检查日志',23,'change_servicehealthlog'),(91,'Can delete 健康检查日志',23,'delete_servicehealthlog'),(92,'Can view 健康检查日志',23,'view_servicehealthlog'),(93,'Can add 定时任务执行明细日志',24,'add_scheduledtasklogentry'),(94,'Can change 定时任务执行明细日志',24,'change_scheduledtasklogentry'),(95,'Can delete 定时任务执行明细日志',24,'delete_scheduledtasklogentry'),(96,'Can view 定时任务执行明细日志',24,'view_scheduledtasklogentry'),(97,'Can add 角色权限',25,'add_rolepermission'),(98,'Can change 角色权限',25,'change_rolepermission'),(99,'Can delete 角色权限',25,'delete_rolepermission'),(100,'Can view 角色权限',25,'view_rolepermission'),(101,'Can add 请求指标',26,'add_requestmetrics'),(102,'Can change 请求指标',26,'change_requestmetrics'),(103,'Can delete 请求指标',26,'delete_requestmetrics'),(104,'Can view 请求指标',26,'view_requestmetrics'),(105,'Can add 操作日志',27,'add_operationlog'),(106,'Can change 操作日志',27,'change_operationlog'),(107,'Can delete 操作日志',27,'delete_operationlog'),(108,'Can view 操作日志',27,'view_operationlog'),(109,'Can add 实例统计',28,'add_instancestats'),(110,'Can change 实例统计',28,'change_instancestats'),(111,'Can delete 实例统计',28,'delete_instancestats'),(112,'Can view 实例统计',28,'view_instancestats'),(113,'Can add 端口探测日志',29,'add_instanceprobelog'),(114,'Can change 端口探测日志',29,'change_instanceprobelog'),(115,'Can delete 端口探测日志',29,'delete_instanceprobelog'),(116,'Can view 端口探测日志',29,'view_instanceprobelog'),(117,'Can add 实例账号',30,'add_instanceaccount'),(118,'Can change 实例账号',30,'change_instanceaccount'),(119,'Can delete 实例账号',30,'delete_instanceaccount'),(120,'Can view 实例账号',30,'view_instanceaccount'),(121,'Can add 域名',31,'add_domain'),(122,'Can change 域名',31,'change_domain'),(123,'Can delete 域名',31,'delete_domain'),(124,'Can view 域名',31,'view_domain'),(125,'Can add 系统配置',32,'add_config'),(126,'Can change 系统配置',32,'change_config'),(127,'Can delete 系统配置',32,'delete_config'),(128,'Can view 系统配置',32,'view_config'),(129,'Can add 证书统计',33,'add_certificatestats'),(130,'Can change 证书统计',33,'change_certificatestats'),(131,'Can delete 证书统计',33,'delete_certificatestats'),(132,'Can view 证书统计',33,'view_certificatestats'),(133,'Can add 证书操作日志',34,'add_certificateoperationlog'),(134,'Can change 证书操作日志',34,'change_certificateoperationlog'),(135,'Can delete 证书操作日志',34,'delete_certificateoperationlog'),(136,'Can view 证书操作日志',34,'view_certificateoperationlog'),(137,'Can add API Key',35,'add_apikey'),(138,'Can change API Key',35,'change_apikey'),(139,'Can delete API Key',35,'delete_apikey'),(140,'Can view API Key',35,'view_apikey'),(141,'Can add API调用日志',36,'add_apicalllog'),(142,'Can change API调用日志',36,'change_apicalllog'),(143,'Can delete API调用日志',36,'delete_apicalllog'),(144,'Can view API调用日志',36,'view_apicalllog'),(145,'Can add 账户组织关联',37,'add_accounttenantmembership'),(146,'Can change 账户组织关联',37,'change_accounttenantmembership'),(147,'Can delete 账户组织关联',37,'delete_accounttenantmembership'),(148,'Can view 账户组织关联',37,'view_accounttenantmembership'),(149,'Can add 账户角色',38,'add_accountrole'),(150,'Can change 账户角色',38,'change_accountrole'),(151,'Can delete 账户角色',38,'delete_accountrole'),(152,'Can view 账户角色',38,'view_accountrole'),(153,'Can add 操作日志',39,'add_accountoperationlog'),(154,'Can change 操作日志',39,'change_accountoperationlog'),(155,'Can delete 操作日志',39,'delete_accountoperationlog'),(156,'Can view 操作日志',39,'view_accountoperationlog');
/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `business_line`
--

DROP TABLE IF EXISTS `business_line`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `business_line` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `code` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`),
  UNIQUE KEY `code` (`code`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `business_line`
--

LOCK TABLES `business_line` WRITE;
/*!40000 ALTER TABLE `business_line` DISABLE KEYS */;
INSERT INTO `business_line` VALUES (1,NULL,NULL,'2026-08-19 13:20:23.098861','2026-08-19 13:20:23.098865','电商业务线','ecommerce','电商业务相关域名','active');
/*!40000 ALTER TABLE `business_line` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `certificate`
--

DROP TABLE IF EXISTS `certificate`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `certificate` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `cert_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `issuer` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `not_before` datetime(6) NOT NULL,
  `not_after` datetime(6) NOT NULL,
  `cert_content` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `cert_serial` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `encrypted_private_key` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `private_key_hash` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `auto_renew` tinyint(1) NOT NULL,
  `renewal_reminder_sent` tinyint(1) NOT NULL,
  `subject_alternate_names` json NOT NULL,
  `last_verify_time` datetime(6) DEFAULT NULL,
  `last_verify_result` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `business_line_id` bigint NOT NULL,
  `domain_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `certificate_domain__71d9f7_idx` (`domain_id`,`status`),
  KEY `certificate_not_aft_af7b45_idx` (`not_after`),
  KEY `certificate_busines_e4f6a2_idx` (`business_line_id`,`status`),
  CONSTRAINT `certificate_business_line_id_37d7e7c1_fk_business_line_id` FOREIGN KEY (`business_line_id`) REFERENCES `business_line` (`id`),
  CONSTRAINT `certificate_domain_id_3a24605d_fk_domain_id` FOREIGN KEY (`domain_id`) REFERENCES `domain` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `certificate`
--

LOCK TABLES `certificate` WRITE;
/*!40000 ALTER TABLE `certificate` DISABLE KEYS */;
INSERT INTO `certificate` VALUES (1,NULL,NULL,'2026-08-19 13:20:23.104928','2026-08-19 13:20:23.104932','single','Let\'s Encrypt','2026-07-20 13:20:23.104180','2027-03-07 13:20:23.104180','-----BEGIN CERTIFICATE-----\nMOCK_CERT_FOR_DEMO_ONLY\n-----END CERTIFICATE-----','516902d3c334dac6','MOCK_ENCRYPTED_PRIVATE_KEY_FOR_DEMO','2663d70dbc3dd3994e5c58571e953ee6','active',1,0,'[]',NULL,NULL,1,1),(2,NULL,NULL,'2026-08-19 13:20:23.106015','2026-08-19 13:20:23.106018','single','Let\'s Encrypt','2026-07-20 13:20:23.104180','2026-10-03 13:20:23.104180','-----BEGIN CERTIFICATE-----\nMOCK_CERT_FOR_DEMO_ONLY\n-----END CERTIFICATE-----','5984e3cd3a739df8','MOCK_ENCRYPTED_PRIVATE_KEY_FOR_DEMO','e8463b4898ff312226d89124726fe4ef','active',0,0,'[]',NULL,NULL,1,2),(3,NULL,NULL,'2026-08-19 13:20:23.107091','2026-08-19 13:20:23.107094','wildcard','Let\'s Encrypt','2026-07-20 13:20:23.104180','2026-09-03 13:20:23.104180','-----BEGIN CERTIFICATE-----\nMOCK_CERT_FOR_DEMO_ONLY\n-----END CERTIFICATE-----','102a619cd207f8f0','MOCK_ENCRYPTED_PRIVATE_KEY_FOR_DEMO','bc41cb273a8eada82c969a70df16da27','active',0,0,'[]',NULL,NULL,1,3);
/*!40000 ALTER TABLE `certificate` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `certificate_operation_log`
--

DROP TABLE IF EXISTS `certificate_operation_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `certificate_operation_log` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `operation_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `detail` json NOT NULL,
  `certificate_id` bigint NOT NULL,
  `operator_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `certificate_operatio_certificate_id_6fe28fda_fk_certifica` (`certificate_id`),
  KEY `certificate_operation_log_operator_id_a7f9cd67_fk_account_id` (`operator_id`),
  CONSTRAINT `certificate_operatio_certificate_id_6fe28fda_fk_certifica` FOREIGN KEY (`certificate_id`) REFERENCES `certificate` (`id`),
  CONSTRAINT `certificate_operation_log_operator_id_a7f9cd67_fk_account_id` FOREIGN KEY (`operator_id`) REFERENCES `account` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `certificate_operation_log`
--

LOCK TABLES `certificate_operation_log` WRITE;
/*!40000 ALTER TABLE `certificate_operation_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `certificate_operation_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `certificate_stats`
--

DROP TABLE IF EXISTS `certificate_stats`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `certificate_stats` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `stat_date` date NOT NULL,
  `tier_7_count` int NOT NULL,
  `tier_30_count` int NOT NULL,
  `tier_90_count` int NOT NULL,
  `tier_other_count` int NOT NULL,
  `total_count` int NOT NULL,
  `business_line_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `certificate_stats_business_line_id_stat_date_aedac965_uniq` (`business_line_id`,`stat_date`),
  CONSTRAINT `certificate_stats_business_line_id_cdc62a5c_fk_business_line_id` FOREIGN KEY (`business_line_id`) REFERENCES `business_line` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `certificate_stats`
--

LOCK TABLES `certificate_stats` WRITE;
/*!40000 ALTER TABLE `certificate_stats` DISABLE KEYS */;
/*!40000 ALTER TABLE `certificate_stats` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `database_cluster`
--

DROP TABLE IF EXISTS `database_cluster`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `database_cluster` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `code` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `cluster_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` tinyint(1) NOT NULL,
  `tenant_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  KEY `database_cluster_tenant_id_046e51dd_fk_tenant_id` (`tenant_id`),
  CONSTRAINT `database_cluster_tenant_id_046e51dd_fk_tenant_id` FOREIGN KEY (`tenant_id`) REFERENCES `tenant` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `database_cluster`
--

LOCK TABLES `database_cluster` WRITE;
/*!40000 ALTER TABLE `database_cluster` DISABLE KEYS */;
INSERT INTO `database_cluster` VALUES (1,NULL,NULL,'2026-08-19 13:20:23.115571','2026-08-19 13:20:23.115574','主库集群','main-cluster','master_slave','生产主库',1,2);
/*!40000 ALTER TABLE `database_cluster` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `database_instance`
--

DROP TABLE IF EXISTS `database_instance`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `database_instance` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `code` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `db_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `host` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `port` int NOT NULL,
  `version` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `last_check_time` datetime(6) DEFAULT NULL,
  `last_check_result` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `cluster_id` bigint DEFAULT NULL,
  `department_id` bigint DEFAULT NULL,
  `tenant_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `database_instance_tenant_id_code_84b26a5b_uniq` (`tenant_id`,`code`),
  KEY `database_instance_department_id_36f36105_fk_instance_` (`department_id`),
  KEY `database_instance_cluster_id_f668190a_fk_database_cluster_id` (`cluster_id`),
  CONSTRAINT `database_instance_cluster_id_f668190a_fk_database_cluster_id` FOREIGN KEY (`cluster_id`) REFERENCES `database_cluster` (`id`),
  CONSTRAINT `database_instance_department_id_36f36105_fk_instance_` FOREIGN KEY (`department_id`) REFERENCES `instance_department` (`id`),
  CONSTRAINT `database_instance_tenant_id_6abf6d2a_fk_tenant_id` FOREIGN KEY (`tenant_id`) REFERENCES `tenant` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `database_instance`
--

LOCK TABLES `database_instance` WRITE;
/*!40000 ALTER TABLE `database_instance` DISABLE KEYS */;
INSERT INTO `database_instance` VALUES (1,NULL,NULL,'2026-08-19 13:20:23.117896','2026-08-19 13:20:23.117900','mysql-prod-01','mysql-prod-01','mysql','10.0.1.10',3306,'5.7','online','mysql 演示实例',1,'2026-08-19 13:20:23.116274','ok',1,1,2),(2,NULL,NULL,'2026-08-19 13:20:23.119211','2026-08-19 13:20:23.119214','redis-cache-01','redis-cache-01','redis','10.0.2.20',6379,'','online','redis 演示实例',1,'2026-08-19 13:20:23.118843','ok',1,1,2),(3,NULL,NULL,'2026-08-19 13:20:23.120418','2026-08-19 13:20:23.120422','mongo-log-01','mongo-log-01','mongodb','10.0.3.30',27017,'','maintenance','mongodb 演示实例',1,'2026-08-19 13:20:23.120042','ok',1,1,2);
/*!40000 ALTER TABLE `database_instance` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_admin_log`
--

DROP TABLE IF EXISTS `django_admin_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_admin_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext COLLATE utf8mb4_unicode_ci,
  `object_repr` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,
  `action_flag` smallint unsigned NOT NULL,
  `change_message` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `content_type_id` int DEFAULT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_account_id` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_account_id` FOREIGN KEY (`user_id`) REFERENCES `account` (`id`),
  CONSTRAINT `django_admin_log_chk_1` CHECK ((`action_flag` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_admin_log`
--

LOCK TABLES `django_admin_log` WRITE;
/*!40000 ALTER TABLE `django_admin_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_admin_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_apscheduler_djangojob`
--

DROP TABLE IF EXISTS `django_apscheduler_djangojob`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_apscheduler_djangojob` (
  `id` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `next_run_time` datetime(6) DEFAULT NULL,
  `job_state` longblob NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_apscheduler_djangojob_next_run_time_2f022619` (`next_run_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_apscheduler_djangojob`
--

LOCK TABLES `django_apscheduler_djangojob` WRITE;
/*!40000 ALTER TABLE `django_apscheduler_djangojob` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_apscheduler_djangojob` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_apscheduler_djangojobexecution`
--

DROP TABLE IF EXISTS `django_apscheduler_djangojobexecution`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_apscheduler_djangojobexecution` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `status` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `run_time` datetime(6) NOT NULL,
  `duration` decimal(15,2) DEFAULT NULL,
  `finished` decimal(15,2) DEFAULT NULL,
  `exception` varchar(1000) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `traceback` longtext COLLATE utf8mb4_unicode_ci,
  `job_id` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_job_executions` (`job_id`,`run_time`),
  KEY `django_apscheduler_djangojobexecution_run_time_16edd96b` (`run_time`),
  CONSTRAINT `django_apscheduler_djangojobexecution_job_id_daf5090a_fk` FOREIGN KEY (`job_id`) REFERENCES `django_apscheduler_djangojob` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_apscheduler_djangojobexecution`
--

LOCK TABLES `django_apscheduler_djangojobexecution` WRITE;
/*!40000 ALTER TABLE `django_apscheduler_djangojobexecution` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_apscheduler_djangojobexecution` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_content_type`
--

DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `model` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=40 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_content_type`
--

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` VALUES (1,'admin','logentry'),(3,'auth','group'),(2,'auth','permission'),(4,'contenttypes','contenttype'),(6,'django_apscheduler','djangojob'),(7,'django_apscheduler','djangojobexecution'),(5,'sessions','session'),(8,'v1','account'),(39,'v1','accountoperationlog'),(38,'v1','accountrole'),(37,'v1','accounttenantmembership'),(36,'v1','apicalllog'),(35,'v1','apikey'),(9,'v1','businessline'),(10,'v1','certificate'),(34,'v1','certificateoperationlog'),(33,'v1','certificatestats'),(32,'v1','config'),(11,'v1','databasecluster'),(12,'v1','databaseinstance'),(31,'v1','domain'),(30,'v1','instanceaccount'),(13,'v1','instancedepartment'),(29,'v1','instanceprobelog'),(28,'v1','instancestats'),(27,'v1','operationlog'),(14,'v1','permission'),(26,'v1','requestmetrics'),(15,'v1','role'),(25,'v1','rolepermission'),(16,'v1','scheduledtask'),(17,'v1','scheduledtasklog'),(24,'v1','scheduledtasklogentry'),(18,'v1','service'),(23,'v1','servicehealthlog'),(22,'v1','servicehealthstats'),(19,'v1','serviceteam'),(21,'v1','systemconfig'),(20,'v1','tenant');
/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_migrations`
--

DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` int NOT NULL AUTO_INCREMENT,
  `app` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=29 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_migrations`
--

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` VALUES (1,'v1','0001_initial','2026-08-19 12:35:05.161643'),(2,'contenttypes','0001_initial','2026-08-19 12:35:05.168200'),(3,'admin','0001_initial','2026-08-19 12:35:05.193126'),(4,'admin','0002_logentry_remove_auto_add','2026-08-19 12:35:05.196259'),(5,'admin','0003_logentry_add_action_flag_choices','2026-08-19 12:35:05.199040'),(6,'contenttypes','0002_remove_content_type_name','2026-08-19 12:35:05.218231'),(7,'auth','0001_initial','2026-08-19 12:35:05.268820'),(8,'auth','0002_alter_permission_name_max_length','2026-08-19 12:35:05.284754'),(9,'auth','0003_alter_user_email_max_length','2026-08-19 12:35:05.287118'),(10,'auth','0004_alter_user_username_opts','2026-08-19 12:35:05.289274'),(11,'auth','0005_alter_user_last_login_null','2026-08-19 12:35:05.291255'),(12,'auth','0006_require_contenttypes_0002','2026-08-19 12:35:05.291992'),(13,'auth','0007_alter_validators_add_error_messages','2026-08-19 12:35:05.293618'),(14,'auth','0008_alter_user_username_max_length','2026-08-19 12:35:05.295460'),(15,'auth','0009_alter_user_last_name_max_length','2026-08-19 12:35:05.297738'),(16,'auth','0010_alter_group_name_max_length','2026-08-19 12:35:05.308387'),(17,'auth','0011_update_proxy_permissions','2026-08-19 12:35:05.316978'),(18,'auth','0012_alter_user_first_name_max_length','2026-08-19 12:35:05.319275'),(19,'django_apscheduler','0001_initial','2026-08-19 12:35:05.336067'),(20,'django_apscheduler','0002_auto_20180412_0758','2026-08-19 12:35:05.342880'),(21,'django_apscheduler','0003_auto_20200716_1632','2026-08-19 12:35:05.349443'),(22,'django_apscheduler','0004_auto_20200717_1043','2026-08-19 12:35:05.374505'),(23,'django_apscheduler','0005_migrate_name_to_id','2026-08-19 12:35:05.384081'),(24,'django_apscheduler','0006_remove_djangojob_name','2026-08-19 12:35:05.390623'),(25,'django_apscheduler','0007_auto_20200717_1404','2026-08-19 12:35:05.398410'),(26,'django_apscheduler','0008_remove_djangojobexecution_started','2026-08-19 12:35:05.404575'),(27,'django_apscheduler','0009_djangojobexecution_unique_job_executions','2026-08-19 12:35:05.408388'),(28,'sessions','0001_initial','2026-08-19 12:35:05.413901');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_session`
--

DROP TABLE IF EXISTS `django_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `session_data` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_session`
--

LOCK TABLES `django_session` WRITE;
/*!40000 ALTER TABLE `django_session` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_session` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `domain`
--

DROP TABLE IF EXISTS `domain`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `domain` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `domain` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `domain_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_https_enabled` tinyint(1) NOT NULL,
  `description` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `last_check_time` datetime(6) DEFAULT NULL,
  `last_check_status` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `business_line_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `domain` (`domain`),
  KEY `domain_domain_1f57e4_idx` (`domain`),
  KEY `domain_busines_dc3ad3_idx` (`business_line_id`,`status`),
  CONSTRAINT `domain_business_line_id_6ab91956_fk_business_line_id` FOREIGN KEY (`business_line_id`) REFERENCES `business_line` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `domain`
--

LOCK TABLES `domain` WRITE;
/*!40000 ALTER TABLE `domain` DISABLE KEYS */;
INSERT INTO `domain` VALUES (1,NULL,NULL,'2026-08-19 13:20:23.100106','2026-08-19 13:20:23.100110','api.example.com','primary',1,'primary 类型演示域名','active',NULL,NULL,1),(2,NULL,NULL,'2026-08-19 13:20:23.101971','2026-08-19 13:20:23.101974','www.example.com','primary',1,'primary 类型演示域名','active',NULL,NULL,1),(3,NULL,NULL,'2026-08-19 13:20:23.103636','2026-08-19 13:20:23.103640','*.api.example.com','wildcard',1,'wildcard 类型演示域名','active',NULL,NULL,1);
/*!40000 ALTER TABLE `domain` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `instance_account`
--

DROP TABLE IF EXISTS `instance_account`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `instance_account` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `username` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `encrypted_password` varchar(512) COLLATE utf8mb4_unicode_ci NOT NULL,
  `password_hash` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `last_rotation_time` datetime(6) DEFAULT NULL,
  `rotation_interval_hours` int NOT NULL,
  `instance_id` bigint NOT NULL,
  `tenant_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `instance_account_instance_id_username_f8ff5945_uniq` (`instance_id`,`username`),
  KEY `instance_account_tenant_id_30f8bc52_fk_tenant_id` (`tenant_id`),
  CONSTRAINT `instance_account_instance_id_53a7a305_fk_database_instance_id` FOREIGN KEY (`instance_id`) REFERENCES `database_instance` (`id`),
  CONSTRAINT `instance_account_tenant_id_30f8bc52_fk_tenant_id` FOREIGN KEY (`tenant_id`) REFERENCES `tenant` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `instance_account`
--

LOCK TABLES `instance_account` WRITE;
/*!40000 ALTER TABLE `instance_account` DISABLE KEYS */;
INSERT INTO `instance_account` VALUES (1,NULL,NULL,'2026-08-19 13:20:23.168271','2026-08-19 13:20:23.168275','root','pbkdf2_sha256$600000$17PmU6SoLT8fsv58hpMhpO$XEoTGTv+18eVoZ1j1opsuaQLdzyONVRcbH9Xr1SzdPs=','c05f03869f6ee918fbc8c610e41f4713','MySQL root 账号（演示）',1,NULL,12,1,2);
/*!40000 ALTER TABLE `instance_account` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `instance_department`
--

DROP TABLE IF EXISTS `instance_department`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `instance_department` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `code` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` tinyint(1) NOT NULL,
  `parent_id` bigint DEFAULT NULL,
  `tenant_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  UNIQUE KEY `instance_department_tenant_id_code_4b2c1325_uniq` (`tenant_id`,`code`),
  KEY `instance_department_parent_id_ff30ae56_fk_instance_department_id` (`parent_id`),
  CONSTRAINT `instance_department_parent_id_ff30ae56_fk_instance_department_id` FOREIGN KEY (`parent_id`) REFERENCES `instance_department` (`id`),
  CONSTRAINT `instance_department_tenant_id_8cbf172b_fk_tenant_id` FOREIGN KEY (`tenant_id`) REFERENCES `tenant` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `instance_department`
--

LOCK TABLES `instance_department` WRITE;
/*!40000 ALTER TABLE `instance_department` DISABLE KEYS */;
INSERT INTO `instance_department` VALUES (1,NULL,NULL,'2026-08-19 13:20:23.114403','2026-08-19 13:20:23.114407','数据组','data-team','负责数据库运维',1,NULL,2);
/*!40000 ALTER TABLE `instance_department` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `instance_probe_log`
--

DROP TABLE IF EXISTS `instance_probe_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `instance_probe_log` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `is_reachable` tinyint(1) NOT NULL,
  `response_time_ms` double DEFAULT NULL,
  `error_message` varchar(512) COLLATE utf8mb4_unicode_ci NOT NULL,
  `probe_method` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `instance_id` bigint NOT NULL,
  `tenant_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `instance_pr_instanc_3d0e5c_idx` (`instance_id`,`created_at` DESC),
  KEY `instance_probe_log_tenant_id_f6c08a1e_fk_tenant_id` (`tenant_id`),
  CONSTRAINT `instance_probe_log_instance_id_b4b24bd9_fk_database_instance_id` FOREIGN KEY (`instance_id`) REFERENCES `database_instance` (`id`),
  CONSTRAINT `instance_probe_log_tenant_id_f6c08a1e_fk_tenant_id` FOREIGN KEY (`tenant_id`) REFERENCES `tenant` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `instance_probe_log`
--

LOCK TABLES `instance_probe_log` WRITE;
/*!40000 ALTER TABLE `instance_probe_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `instance_probe_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `instance_stats`
--

DROP TABLE IF EXISTS `instance_stats`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `instance_stats` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `stat_date` date NOT NULL,
  `db_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `total_count` int NOT NULL,
  `online_count` int NOT NULL,
  `offline_count` int NOT NULL,
  `error_count` int NOT NULL,
  `cluster_id` bigint DEFAULT NULL,
  `department_id` bigint DEFAULT NULL,
  `tenant_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `instance_stats_tenant_id_stat_date_depa_658fc107_uniq` (`tenant_id`,`stat_date`,`department_id`,`cluster_id`,`db_type`),
  KEY `instance_st_tenant__05ddc2_idx` (`tenant_id`,`stat_date`),
  KEY `instance_st_departm_36db9f_idx` (`department_id`),
  KEY `instance_st_cluster_ba6336_idx` (`cluster_id`),
  CONSTRAINT `instance_stats_cluster_id_2b2dedf5_fk_database_cluster_id` FOREIGN KEY (`cluster_id`) REFERENCES `database_cluster` (`id`),
  CONSTRAINT `instance_stats_department_id_6fbf5f5a_fk_instance_department_id` FOREIGN KEY (`department_id`) REFERENCES `instance_department` (`id`),
  CONSTRAINT `instance_stats_tenant_id_3d87dbca_fk_tenant_id` FOREIGN KEY (`tenant_id`) REFERENCES `tenant` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `instance_stats`
--

LOCK TABLES `instance_stats` WRITE;
/*!40000 ALTER TABLE `instance_stats` DISABLE KEYS */;
/*!40000 ALTER TABLE `instance_stats` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `operation_log`
--

DROP TABLE IF EXISTS `operation_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `operation_log` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `account_id` bigint DEFAULT NULL,
  `account_name` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `user_type` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `account_type` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `module` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `operation` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `target_type` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `target_id` varchar(128) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `target_name` varchar(128) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `detail` json DEFAULT NULL,
  `raw_response` longtext COLLATE utf8mb4_unicode_ci,
  `request_ip` char(39) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `request_method` varchar(16) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `request_url` varchar(512) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `request_params` json DEFAULT NULL,
  `user_agent` varchar(512) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `status_code` int DEFAULT NULL,
  `result` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `error_msg` longtext COLLATE utf8mb4_unicode_ci,
  `duration_ms` int DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `operation_log_account_id_a2262d1e` (`account_id`),
  KEY `operation_log_created_at_c6f837fa` (`created_at`),
  KEY `operation_l_account_ca4cc5_idx` (`account_id`,`created_at`),
  KEY `operation_l_module_3a172c_idx` (`module`,`operation`),
  KEY `operation_l_target__bedaa4_idx` (`target_type`,`target_id`),
  KEY `operation_l_result_ab04fb_idx` (`result`,`created_at`)
) ENGINE=InnoDB AUTO_INCREMENT=371 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `operation_log`
--

LOCK TABLES `operation_log` WRITE;
/*!40000 ALTER TABLE `operation_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `operation_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `permission`
--

DROP TABLE IF EXISTS `permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `permission` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `codename` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `module` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `description` varchar(256) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `sort_order` int NOT NULL,
  `status` smallint NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `parent_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `codename` (`codename`),
  KEY `permission_parent_id_76a7ebfb_fk_permission_id` (`parent_id`),
  CONSTRAINT `permission_parent_id_76a7ebfb_fk_permission_id` FOREIGN KEY (`parent_id`) REFERENCES `permission` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `permission`
--

LOCK TABLES `permission` WRITE;
/*!40000 ALTER TABLE `permission` DISABLE KEYS */;
INSERT INTO `permission` VALUES (1,'查看组织','tenant.view','组织',NULL,0,1,'2026-08-19 13:20:23.032658','2026-08-19 13:20:23.032662',NULL),(2,'查看账户','account.view','账户',NULL,0,1,'2026-08-19 13:20:23.033380','2026-08-19 13:20:23.033383',NULL),(3,'查看证书','certificate.view','证书',NULL,0,1,'2026-08-19 13:20:23.034115','2026-08-19 13:20:23.034119',NULL),(4,'续签证书','certificate.renew','证书',NULL,0,1,'2026-08-19 13:20:23.034793','2026-08-19 13:20:23.034796',NULL),(5,'查看服务健康','health.view','服务健康',NULL,0,1,'2026-08-19 13:20:23.035540','2026-08-19 13:20:23.035544',NULL),(6,'查看数据库实例','instance.view','数据库实例',NULL,0,1,'2026-08-19 13:20:23.036134','2026-08-19 13:20:23.036137',NULL),(7,'查看定时任务','task.view','定时任务',NULL,0,1,'2026-08-19 13:20:23.036801','2026-08-19 13:20:23.036804',NULL),(8,'查看操作日志','log.view','日志',NULL,0,1,'2026-08-19 13:20:23.037411','2026-08-19 13:20:23.037414',NULL);
/*!40000 ALTER TABLE `permission` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `request_metrics`
--

DROP TABLE IF EXISTS `request_metrics`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `request_metrics` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `method` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `path` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status_code` int NOT NULL,
  `duration_ms` double NOT NULL,
  `tenant_id` bigint DEFAULT NULL,
  `user_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `request_met_tenant__63ffa0_idx` (`tenant_id`,`created_at` DESC),
  KEY `request_met_path_ca0336_idx` (`path`,`created_at` DESC),
  KEY `request_met_status__c0c25f_idx` (`status_code`),
  KEY `request_metrics_user_id_cadbb030_fk_account_id` (`user_id`),
  CONSTRAINT `request_metrics_tenant_id_1a9a0e4e_fk_tenant_id` FOREIGN KEY (`tenant_id`) REFERENCES `tenant` (`id`),
  CONSTRAINT `request_metrics_user_id_cadbb030_fk_account_id` FOREIGN KEY (`user_id`) REFERENCES `account` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `request_metrics`
--

LOCK TABLES `request_metrics` WRITE;
/*!40000 ALTER TABLE `request_metrics` DISABLE KEYS */;
/*!40000 ALTER TABLE `request_metrics` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `role`
--

DROP TABLE IF EXISTS `role`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `role` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `code` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` varchar(256) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `status` smallint NOT NULL,
  `sort_order` int NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`),
  UNIQUE KEY `code` (`code`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `role`
--

LOCK TABLES `role` WRITE;
/*!40000 ALTER TABLE `role` DISABLE KEYS */;
INSERT INTO `role` VALUES (1,'超级管理员','super_admin','拥有所有权限',1,1,'2026-08-19 13:20:23.030427','2026-08-19 13:21:21.276629'),(2,'普通用户','normal_user','只读权限',1,10,'2026-08-19 13:20:23.031301','2026-08-19 13:21:21.277813');
/*!40000 ALTER TABLE `role` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `role_permission`
--

DROP TABLE IF EXISTS `role_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `role_permission` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_at` datetime(6) NOT NULL,
  `permission_id` bigint NOT NULL,
  `role_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `role_permission_role_id_permission_id_0a48a767_uniq` (`role_id`,`permission_id`),
  KEY `role_permission_permission_id_ee9c5982_fk_permission_id` (`permission_id`),
  CONSTRAINT `role_permission_permission_id_ee9c5982_fk_permission_id` FOREIGN KEY (`permission_id`) REFERENCES `permission` (`id`),
  CONSTRAINT `role_permission_role_id_877a80a4_fk_role_id` FOREIGN KEY (`role_id`) REFERENCES `role` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=29 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `role_permission`
--

LOCK TABLES `role_permission` WRITE;
/*!40000 ALTER TABLE `role_permission` DISABLE KEYS */;
INSERT INTO `role_permission` VALUES (9,'2026-08-19 13:20:23.044502',1,2),(10,'2026-08-19 13:20:23.045108',3,2),(11,'2026-08-19 13:20:23.045732',5,2),(12,'2026-08-19 13:20:23.046356',6,2),(13,'2026-08-19 13:20:23.047204',8,2),(21,'2026-08-19 13:22:53.356967',1,1),(22,'2026-08-19 13:22:53.358200',2,1),(23,'2026-08-19 13:22:53.359267',3,1),(24,'2026-08-19 13:22:53.360500',4,1),(25,'2026-08-19 13:22:53.361818',5,1),(26,'2026-08-19 13:22:53.362855',6,1),(27,'2026-08-19 13:22:53.364219',7,1),(28,'2026-08-19 13:22:53.365373',8,1);
/*!40000 ALTER TABLE `role_permission` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `service_health`
--

DROP TABLE IF EXISTS `service_health`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `service_health` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `name` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `code` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `url` varchar(500) COLLATE utf8mb4_unicode_ci NOT NULL,
  `health_check_path` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `environment` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `encrypted_token` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `token_created_at` datetime(6) DEFAULT NULL,
  `token_last_reset_at` datetime(6) DEFAULT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `last_check_time` datetime(6) DEFAULT NULL,
  `last_check_status` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `last_check_response_time` int DEFAULT NULL,
  `description` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `timeout_seconds` int NOT NULL,
  `expected_status_codes` json NOT NULL,
  `team_id` bigint DEFAULT NULL,
  `tenant_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  UNIQUE KEY `service_health_code_tenant_id_41b9321b_uniq` (`code`,`tenant_id`),
  KEY `service_hea_environ_bcce34_idx` (`environment`,`status`),
  KEY `service_hea_team_id_12d8d9_idx` (`team_id`,`status`),
  KEY `service_hea_tenant__0e797a_idx` (`tenant_id`,`status`),
  KEY `service_hea_last_ch_f9f6ba_idx` (`last_check_status`),
  KEY `service_health_environment_370dcc3c` (`environment`),
  CONSTRAINT `service_health_team_id_e203d723_fk_service_team_id` FOREIGN KEY (`team_id`) REFERENCES `service_team` (`id`),
  CONSTRAINT `service_health_tenant_id_4cc25378_fk_tenant_id` FOREIGN KEY (`tenant_id`) REFERENCES `tenant` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `service_health`
--

LOCK TABLES `service_health` WRITE;
/*!40000 ALTER TABLE `service_health` DISABLE KEYS */;
INSERT INTO `service_health` VALUES (1,NULL,NULL,'2026-08-19 13:20:23.110866','2026-08-19 13:20:23.110869','prod-API 网关','prod-api-gateway','https://api.example.com/health','/health','prod','',NULL,NULL,'active','2026-08-19 13:20:23.109654','healthy',120,'prod 环境 API 网关',10,'[200, 204]',1,2),(2,NULL,NULL,'2026-08-19 13:20:23.112903','2026-08-19 13:20:23.112906','test-API 网关','test-api-gateway','https://test-api.example.com/health','/health','test','',NULL,NULL,'active','2026-08-19 13:20:23.111902','healthy',120,'test 环境 API 网关',10,'[200, 204]',1,2);
/*!40000 ALTER TABLE `service_health` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `service_health_log`
--

DROP TABLE IF EXISTS `service_health_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `service_health_log` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `status_code` int DEFAULT NULL,
  `is_healthy` tinyint(1) NOT NULL,
  `response_time_ms` int DEFAULT NULL,
  `error_message` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `response_body_preview` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `checked_at` datetime(6) NOT NULL,
  `service_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `service_hea_service_a2b4b0_idx` (`service_id`,`checked_at` DESC),
  KEY `service_hea_service_f1e76e_idx` (`service_id`,`is_healthy`,`checked_at` DESC),
  KEY `service_hea_checked_5ffdfe_idx` (`checked_at`),
  KEY `service_health_log_checked_at_5ebb809c` (`checked_at`),
  CONSTRAINT `service_health_log_service_id_d873fc53_fk_service_health_id` FOREIGN KEY (`service_id`) REFERENCES `service_health` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `service_health_log`
--

LOCK TABLES `service_health_log` WRITE;
/*!40000 ALTER TABLE `service_health_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `service_health_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `service_health_stats`
--

DROP TABLE IF EXISTS `service_health_stats`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `service_health_stats` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `environment` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `stats_date` date NOT NULL,
  `total_checks` int NOT NULL,
  `successful_checks` int NOT NULL,
  `failed_checks` int NOT NULL,
  `health_rate` decimal(5,2) NOT NULL,
  `avg_response_time_ms` decimal(10,2) NOT NULL,
  `service_id` bigint NOT NULL,
  `team_id` bigint DEFAULT NULL,
  `tenant_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `service_health_stats_service_id_stats_date_8b6b5ba9_uniq` (`service_id`,`stats_date`),
  KEY `service_hea_environ_b4a4d9_idx` (`environment`,`stats_date`),
  KEY `service_hea_team_id_9752e9_idx` (`team_id`,`stats_date`),
  KEY `service_hea_tenant__6e9d3a_idx` (`tenant_id`,`stats_date`),
  KEY `service_hea_service_4da3c7_idx` (`service_id`,`stats_date`),
  KEY `service_health_stats_environment_874a1328` (`environment`),
  KEY `service_health_stats_stats_date_66d01b6e` (`stats_date`),
  CONSTRAINT `service_health_stats_service_id_51e34df6_fk_service_health_id` FOREIGN KEY (`service_id`) REFERENCES `service_health` (`id`),
  CONSTRAINT `service_health_stats_team_id_94503931_fk_service_team_id` FOREIGN KEY (`team_id`) REFERENCES `service_team` (`id`),
  CONSTRAINT `service_health_stats_tenant_id_c6220398_fk_tenant_id` FOREIGN KEY (`tenant_id`) REFERENCES `tenant` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `service_health_stats`
--

LOCK TABLES `service_health_stats` WRITE;
/*!40000 ALTER TABLE `service_health_stats` DISABLE KEYS */;
/*!40000 ALTER TABLE `service_health_stats` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `service_team`
--

DROP TABLE IF EXISTS `service_team`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `service_team` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `code` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `contact_email` varchar(254) COLLATE utf8mb4_unicode_ci NOT NULL,
  `contact_phone` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`),
  UNIQUE KEY `code` (`code`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `service_team`
--

LOCK TABLES `service_team` WRITE;
/*!40000 ALTER TABLE `service_team` DISABLE KEYS */;
INSERT INTO `service_team` VALUES (1,NULL,NULL,'2026-08-19 13:20:23.108339','2026-08-19 13:21:28.687680','游戏架构团队','infra','负责基础服务','','','active');
/*!40000 ALTER TABLE `service_team` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `system_config`
--

DROP TABLE IF EXISTS `system_config`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `system_config` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `key` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `value` longtext COLLATE utf8mb4_unicode_ci,
  `label` varchar(128) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `description` varchar(256) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `placeholder` varchar(256) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `type` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `group` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `options` json DEFAULT NULL,
  `is_public` tinyint(1) NOT NULL,
  `is_system` tinyint(1) NOT NULL,
  `sort` int NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `tenant_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `system_config_tenant_id_06c26736_fk_tenant_id` (`tenant_id`),
  KEY `system_config_key_a87681b1` (`key`),
  CONSTRAINT `system_config_tenant_id_06c26736_fk_tenant_id` FOREIGN KEY (`tenant_id`) REFERENCES `tenant` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `system_config`
--

LOCK TABLES `system_config` WRITE;
/*!40000 ALTER TABLE `system_config` DISABLE KEYS */;
INSERT INTO `system_config` VALUES (1,'maintenance_mode','false','维护模式','开启后所有非管理员无法访问',NULL,'boolean','system',NULL,1,0,0,'2026-08-19 13:20:23.171794','2026-08-19 13:20:23.171798',NULL);
/*!40000 ALTER TABLE `system_config` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `tenant`
--

DROP TABLE IF EXISTS `tenant`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tenant` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `code` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `logo` varchar(512) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `domain` varchar(128) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `description` longtext COLLATE utf8mb4_unicode_ci,
  `contact` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `mobile` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `email` varchar(254) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `max_users` int NOT NULL,
  `expire_time` datetime(6) DEFAULT NULL,
  `settings` json NOT NULL,
  `status` smallint NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `tenant`
--

LOCK TABLES `tenant` WRITE;
/*!40000 ALTER TABLE `tenant` DISABLE KEYS */;
INSERT INTO `tenant` VALUES (1,'默认组织','default',NULL,NULL,NULL,NULL,NULL,NULL,0,NULL,'{}',1,'2026-08-19 13:01:05.147530','2026-08-19 13:01:05.147546'),(2,'示例公司','demo',NULL,NULL,'演示用组织，由 seed_demo_data.py 自动创建','张三','13800138000','admin@example.com',100,NULL,'{}',1,'2026-08-19 13:20:23.028469','2026-08-19 13:20:23.028477');
/*!40000 ALTER TABLE `tenant` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `tencent_scheduled_task`
--

DROP TABLE IF EXISTS `tencent_scheduled_task`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tencent_scheduled_task` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `name` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `task_key` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `cron_expression` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `interval_seconds` int NOT NULL,
  `is_enabled` tinyint(1) NOT NULL,
  `description` longtext COLLATE utf8mb4_unicode_ci,
  `last_run_at` datetime(6) DEFAULT NULL,
  `last_run_duration` int NOT NULL,
  `last_run_status` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `last_run_message` longtext COLLATE utf8mb4_unicode_ci,
  `run_count` int NOT NULL,
  `is_deleted` tinyint(1) NOT NULL,
  `schedule_mode` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `task_key` (`task_key`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `tencent_scheduled_task`
--

LOCK TABLES `tencent_scheduled_task` WRITE;
/*!40000 ALTER TABLE `tencent_scheduled_task` DISABLE KEYS */;
INSERT INTO `tencent_scheduled_task` VALUES (1,'2026-08-19 13:01:05.134283','2026-08-19 13:24:13.077807','实例存活探测-全部','v1.tasks.instance_tasks.probe_all_instances','',0,0,'每 5 分钟探测所有实例端口可达性（Celery Worker）',NULL,0,'',NULL,0,0,'celery'),(2,'2026-08-19 13:01:05.136333','2026-08-19 13:24:12.568202','实例账号密码轮换','v1.tasks.instance_tasks.rotate_instance_passwords','',0,0,'每 12 小时随机轮换所有实例账号密码（Celery Worker）',NULL,0,'',NULL,0,0,'celery'),(3,'2026-08-19 13:01:05.137183','2026-08-19 13:24:11.999344','实例日统计','v1.tasks.instance_tasks.generate_daily_instance_stats','',0,0,'每天 00:00 按部门/集群维度统计实例数量（Celery Worker）',NULL,0,'',NULL,0,0,'celery'),(4,'2026-08-19 13:01:05.137755','2026-08-19 13:24:10.850013','服务健康巡检','v1.tasks.service_tasks.scheduled_health_check','',0,0,'每 1 小时主动巡检所有启用服务并写入日志（Celery Worker）',NULL,0,'',NULL,0,0,'celery'),(5,'2026-08-19 13:01:05.138625','2026-08-19 13:24:09.772773','服务 Token 重置','v1.tasks.service_tasks.reset_service_tokens','',0,0,'每 8 小时重置所有启用服务的巡检 Token（Celery Worker）',NULL,0,'',NULL,0,0,'celery'),(6,'2026-08-19 13:01:05.139797','2026-08-19 13:24:09.076388','服务健康率日统计','v1.tasks.service_tasks.calculate_health_stats','',0,0,'每天 00:00 统计昨天的健康率到 ServiceHealthStats（Celery Worker）',NULL,0,'',NULL,0,0,'celery'),(7,'2026-08-19 13:01:05.140572','2026-08-19 13:24:08.445209','证书续签检查','v1.tasks.certificate_tasks.check_certificate_renewal','',0,0,'每 8 小时检查 30 天内即将过期证书并触发续签（Celery Worker）',NULL,0,'',NULL,0,0,'celery'),(8,'2026-08-19 13:01:05.141415','2026-08-19 13:24:07.321052','证书批量验证','v1.tasks.certificate_tasks.verify_all_certificates','',0,0,'每小时批量验证所有证书可用性（Celery Worker）',NULL,0,'',NULL,0,0,'celery'),(9,'2026-08-19 13:01:05.142061','2026-08-19 13:24:06.479118','证书日统计','v1.tasks.certificate_tasks.generate_daily_certificate_stats','',0,0,'每天 00:00 按业务线分档统计当日证书分布（Celery Worker）',NULL,0,'',NULL,0,0,'celery'),(10,'2026-08-19 13:01:05.142834','2026-08-19 13:01:05.142840','单个证书续签','v1.tasks.certificate_tasks.trigger_renewal','',0,0,'触发单个证书续签（仅手动触发，参数 certificate_id）',NULL,0,'',NULL,0,1,'celery'),(11,'2026-08-19 13:20:23.169475','2026-08-19 13:24:05.996823','证书过期检测','v1.tasks.certificate_tasks.check_certificate_expiry','0 8 * * *',0,0,'每天早上 8 点检查所有证书是否即将过期','2026-08-18 17:20:23.169051',5,'success',NULL,30,0,'scheduler');
/*!40000 ALTER TABLE `tencent_scheduled_task` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `tencent_scheduled_task_log`
--

DROP TABLE IF EXISTS `tencent_scheduled_task_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tencent_scheduled_task_log` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `status` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `duration` int NOT NULL,
  `message` longtext COLLATE utf8mb4_unicode_ci,
  `trigger_type` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `run_at` datetime(6) NOT NULL,
  `task_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `tencent_sch_task_id_54488b_idx` (`task_id`,`run_at` DESC),
  KEY `tencent_sch_trigger_29b6a7_idx` (`trigger_type`,`run_at` DESC),
  CONSTRAINT `tencent_scheduled_ta_task_id_ad0b6ec4_fk_tencent_s` FOREIGN KEY (`task_id`) REFERENCES `tencent_scheduled_task` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `tencent_scheduled_task_log`
--

LOCK TABLES `tencent_scheduled_task_log` WRITE;
/*!40000 ALTER TABLE `tencent_scheduled_task_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `tencent_scheduled_task_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `tencent_scheduled_task_log_entry`
--

DROP TABLE IF EXISTS `tencent_scheduled_task_log_entry`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tencent_scheduled_task_log_entry` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `updated_at` datetime(6) NOT NULL,
  `level` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `message` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `log_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `tencent_sch_log_id_380772_idx` (`log_id`,`created_at`),
  CONSTRAINT `tencent_scheduled_ta_log_id_8dee0273_fk_tencent_s` FOREIGN KEY (`log_id`) REFERENCES `tencent_scheduled_task_log` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `tencent_scheduled_task_log_entry`
--

LOCK TABLES `tencent_scheduled_task_log_entry` WRITE;
/*!40000 ALTER TABLE `tencent_scheduled_task_log_entry` DISABLE KEYS */;
/*!40000 ALTER TABLE `tencent_scheduled_task_log_entry` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping events for database 'cloud_dev'
--

--
-- Dumping routines for database 'cloud_dev'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-08-19 21:29:53

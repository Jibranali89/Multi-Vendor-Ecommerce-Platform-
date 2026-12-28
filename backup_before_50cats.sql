-- MySQL dump 10.13  Distrib 8.0.42, for Linux (x86_64)
--
-- Host: localhost    Database: ecom
-- ------------------------------------------------------
-- Server version	8.0.42-0ubuntu0.20.04.1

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
-- Table structure for table `categories`
--

DROP TABLE IF EXISTS `categories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `categories` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `slug` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `parent_id` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`),
  UNIQUE KEY `slug` (`slug`),
  KEY `fk_cat_parent` (`parent_id`),
  CONSTRAINT `fk_cat_parent` FOREIGN KEY (`parent_id`) REFERENCES `categories` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=26 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `categories`
--

LOCK TABLES `categories` WRITE;
/*!40000 ALTER TABLE `categories` DISABLE KEYS */;
INSERT INTO `categories` VALUES (1,'Electronics','electronics',NULL),(2,'Fashion','fashion',NULL),(3,'Home','home',NULL),(4,'Books','books',NULL),(5,'Beauty','beauty',NULL),(6,'Sports','sports',NULL),(7,'clothing','clothing',NULL),(8,'Footwear','fashion-footwear',2),(9,'Men\'s Clothing','fashion-men-s-clothing',2),(10,'Women\'s Wear','fashion-women-s-wear',2),(11,'Watches & Bags','fashion-watches-bags',2),(12,'Mobiles','electronics-mobiles',1),(13,'Laptops','electronics-laptops',1),(14,'Headphones & Audio','electronics-headphones-audio',1),(15,'Smartwatches','electronics-smartwatches',1),(16,'Running & Shoes','sports-running-shoes',6),(17,'Gym & Fitness','sports-gym-fitness',6),(18,'Cricket & Outdoor','sports-cricket-outdoor',6),(19,'Kitchen & Dining','home-kitchen-dining',3),(20,'Home Decor','home-home-decor',3),(21,'Lighting','home-lighting',3),(22,'novel','books-novel',4),(23,'Grocery & Gourmet','grocery-gourmet',NULL),(24,'Snacks & Beverages','grocery-gourmet-snacks-beverages',23),(25,'Dry Fruits & Nuts','grocery-gourmet-dry-fruits-nuts',23);
/*!40000 ALTER TABLE `categories` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `order_items`
--

DROP TABLE IF EXISTS `order_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `order_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `product_id` int NOT NULL,
  `product_title` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `quantity` int NOT NULL,
  `unit_price` decimal(10,2) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `product_id` (`product_id`),
  KEY `ix_order_items_order_id` (`order_id`),
  CONSTRAINT `order_items_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`),
  CONSTRAINT `order_items_ibfk_2` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `order_items`
--

LOCK TABLES `order_items` WRITE;
/*!40000 ALTER TABLE `order_items` DISABLE KEYS */;
INSERT INTO `order_items` VALUES (1,1,9,'cashew',1,499.00),(2,2,8,'Stainless Steel Insulated Flask 1L',1,699.00),(3,3,6,'Wireless Noise Cancelling Headphones',1,3499.00),(4,4,8,'Stainless Steel Insulated Flask 1L',1,699.00),(5,5,7,'UltraBook 14-inch Core i5',1,52999.00),(6,6,6,'Wireless Noise Cancelling Headphones',1,3499.00);
/*!40000 ALTER TABLE `order_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `orders`
--

DROP TABLE IF EXISTS `orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `orders` (
  `id` int NOT NULL AUTO_INCREMENT,
  `buyer_id` int NOT NULL,
  `vendor_id` int NOT NULL,
  `total_amount` decimal(10,2) NOT NULL,
  `status` enum('pending','confirmed','shipped','delivered','cancelled') COLLATE utf8mb4_unicode_ci NOT NULL,
  `payment_method` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `shipping_address` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  KEY `ix_orders_vendor_id` (`vendor_id`),
  KEY `ix_orders_buyer_id` (`buyer_id`),
  CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`buyer_id`) REFERENCES `users` (`id`),
  CONSTRAINT `orders_ibfk_2` FOREIGN KEY (`vendor_id`) REFERENCES `vendors` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `orders`
--

LOCK TABLES `orders` WRITE;
/*!40000 ALTER TABLE `orders` DISABLE KEYS */;
INSERT INTO `orders` VALUES (1,1,1,499.00,'shipped','Cash on Delivery (COD)','143 shreenath city','2026-12-19 18:00:41'),(2,2,1,699.00,'confirmed','UPI Paid · TXN:SHP45734671','sch no 54 vijay nagar indore','2026-12-19 18:41:57'),(3,7,1,3499.00,'shipped','UPI Paid · TXN:SHP78200878','153 scheme78 indore','2026-12-20 11:42:07'),(4,1,1,699.00,'shipped','UPI Paid · TXN:SHP21394451','vijay nagar','2026-12-22 15:53:27'),(5,1,1,52999.00,'confirmed','UPI Paid · TXN:SHP65540615','abhay prashal','2026-12-23 12:05:19'),(6,2,1,3499.00,'pending','UPI Paid · TXN:SHP36783735','it park indore','2026-12-23 13:05:36');
/*!40000 ALTER TABLE `orders` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `products`
--

DROP TABLE IF EXISTS `products`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `products` (
  `id` int NOT NULL AUTO_INCREMENT,
  `vendor_id` int NOT NULL,
  `category_id` int NOT NULL,
  `title` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` text COLLATE utf8mb4_unicode_ci,
  `price` decimal(10,2) NOT NULL,
  `stock` int NOT NULL,
  `image_url` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `brand` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_products_category_id` (`category_id`),
  KEY `ix_products_vendor_id` (`vendor_id`),
  CONSTRAINT `products_ibfk_1` FOREIGN KEY (`vendor_id`) REFERENCES `vendors` (`id`),
  CONSTRAINT `products_ibfk_2` FOREIGN KEY (`category_id`) REFERENCES `categories` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `products`
--

LOCK TABLES `products` WRITE;
/*!40000 ALTER TABLE `products` DISABLE KEYS */;
INSERT INTO `products` VALUES (1,1,6,'running shoes','Popular running shoes in India span budget daily trainers to cushioned long-distance',499.00,10,'https://www.campusshoes.com/cdn/shop/files/HURRICANE_6G-842_BTGRN-BLK_02.jpg?v=1763548215',1,'2026-12-15 05:59:59',NULL),(2,1,2,'slippers','confirtable',200.00,10,'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS0qP_VBsQGa2mIVofH7Hw2la3OP41mvhKObJq2h_hofw&s',1,'2026-12-15 10:09:17',NULL),(3,1,8,'Puma Smash Casual Sneakers','Lightweight everyday sneakers with cushioned sole',2499.00,15,'https://encrypted-tbn1.gstatic.com/shopping?q=tbn:ANd9GcQpmA9HrGOA5dBonLMKDNEn-n6m7GcjPJwP5fgNCYkUdcWTvbzoRV5tUALMU_q28jGf4kqrNg45ovEudQ82Z1CfSd59sn8QbTUOuvghLepOrHqPlWlVIs8wLm_EnKFaVp5l8_CG5Q&usqp=CAc',1,'2026-12-19 15:09:41','Puma'),(4,1,9,'Classic Cotton Polo T-Shirt','100% breathable cotton slim-fit polo',899.00,25,'https://www.iconicindia.com/cdn/shop/files/2602-ICM-POLO5620_1.jpg?v=1789382022',1,'2026-12-19 15:09:41','Allen Solly'),(5,1,12,'5G Smartphone Pro (128GB)','AMOLED display, 50MP camera, fast charging',18999.00,10,'https://rukminim2.flixcart.com/image/1294/1294/xif0q/mobile/m/e/3/-original-imah37gwn2xbvzhy.jpeg?q=90',1,'2026-12-19 15:09:41','Samsung'),(6,1,14,'Wireless Noise Cancelling Headphones','40-hour battery life with deep bass',3499.00,18,'https://dyson-h.assetsadobe2.com/is/image/content/dam/dyson/leap-petite-global/dynamic-media/headphones/571h/primary/571H-Primary-Ceramic-Cinnabar.png?$responsive$&cropPathE=desktop&fit=stretch,1&wid=577&fmt=webp',1,'2026-12-19 15:09:41','Sony'),(7,1,13,'UltraBook 14-inch Core i5','16GB RAM, 512GB SSD, lightweight metal body',52999.00,5,'https://www.nayajaisa.com/cdn/shop/files/HP_440_G5_Laptop_i5_8th_1.png?v=1781074831&width=720',1,'2026-12-19 15:09:41','Apple'),(8,1,19,'Stainless Steel Insulated Flask 1L','Keeps beverages hot or cold for 24 hours',699.00,28,'https://m.media-amazon.com/images/I/71WjvT5y3TL._AC_UF350,350_QL80_.jpg',1,'2026-12-19 15:09:41','Milton'),(9,1,25,'cashew','healthy and tasty',499.00,9,'https://img.magnific.com/premium-psd/roasted-cashew-nuts-packaging-label-design-with-mockup-yellow-background_136956-243.jpg?semt=ais_hybrid&w=740&q=80',1,'2026-12-19 15:29:30',NULL);
/*!40000 ALTER TABLE `products` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `email` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `password_hash` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `full_name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `phone` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `role` enum('customer','vendor','admin') COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `is_verified` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_users_email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'piyush@gmail.com','$2b$12$wy/kbE.TMRmf09V.M.GyieIEFX7qdCRedFPKAq42KpDPpw/GvPmCe','piyush hatwalne',NULL,'customer',1,'2026-12-12 14:35:33',1),(2,'aman@gmail.com','$2b$12$4/IWHwEz/S7Nmrpi1ihFuO6xBJIpGYAhfz8CGiB/.vKFHdTi3wf/K','aman jhoshi',NULL,'customer',1,'2026-12-12 14:45:18',1),(3,'atul@gmail.com','$2b$12$KKhs6tXoyIulydnWemZeWOiyJS7RVVDz.PoH92nrB4jFVSUs7F.M.','atul sharma',NULL,'vendor',1,'2026-12-12 14:54:24',1),(4,'atul1@gmail.com','$2b$12$u2cRodzRYyhGRz4YKJMwMO5tE30j44ymRxULQyLdOqa9x0Gk.mnpS','atul sharma',NULL,'vendor',1,'2026-12-12 14:57:02',1),(5,'admin@shop.com','$2b$12$6HMqrO9KQUXFmkXo4Ftx2eOVDnTTBPOnja5KewMww.sj6QUCJghBO','Site Admin',NULL,'admin',1,'2026-12-15 05:41:57',1),(6,'piyushhatwalne4@gmail.com','$2b$12$DT1fCgg2rgSiMqKljj4csO5NTa3nRxVfg8GNTx.daF99EdBdxuxCm','mayank hatwalne',NULL,'vendor',1,'2026-12-15 05:49:12',1),(7,'engr.jibran@gmail.com','$2b$12$1pYLqeIIk8SWAuSEp4mGOOa5Tnb4mFmRW/RyzQnSDzpp4eUKj2D.m','jibran ali',NULL,'customer',1,'2026-12-15 10:03:32',1);
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `vendors`
--

DROP TABLE IF EXISTS `vendors`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `vendors` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `store_name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` text COLLATE utf8mb4_unicode_ci,
  `gst_number` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `commission_pct` decimal(5,2) NOT NULL,
  `status` enum('pending','approved','suspended') COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`),
  UNIQUE KEY `store_name` (`store_name`),
  CONSTRAINT `vendors_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `vendors`
--

LOCK TABLES `vendors` WRITE;
/*!40000 ALTER TABLE `vendors` DISABLE KEYS */;
INSERT INTO `vendors` VALUES (1,6,'PrimeMart','PrimeMart (prime) is a German multinational sportswear company founded in 1948 by Rudolf Dassler and headquartered in Herzogenaurach, Germany. It designs, develops, and sells athletic and casual footwear, apparel, and accessories worldwide','22AAAAA0000A1Z5',10.00,'approved','2026-12-15 05:52:33');
/*!40000 ALTER TABLE `vendors` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-25  9:34:18

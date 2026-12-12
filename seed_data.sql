USE restaurant_db;

START TRANSACTION;

-- =========================
-- 1. Branch
-- =========================
INSERT INTO Branch VALUES
(1,'Saviora DHA Lahore','DHA Phase 6 Lahore','03000000001'),
(2,'Saviora Bahria RWP','Bahria Town Rawalpindi','03000000002'),
(3,'Saviora F-10 Islamabad','F-10 Islamabad','03000000003');

-- =========================
-- 2. ROLE
-- =========================
INSERT INTO ROLE VALUES
(1,'Manager','Full access'),
(2,'Assistant Manager','Assist operations'),
(3,'Chef','Cooking'),
(4,'Head Chef','Kitchen control'),
(5,'Waiter','Serving'),
(6,'Cashier','Billing'),
(7,'Cleaner','Hygiene'),
(8,'Inventory Manager','Stock control'),
(9,'Delivery Rider','Delivery'),
(10,'Supervisor','Monitoring');

-- =========================
-- 3. REWARD_TIER
-- =========================
INSERT INTO REWARD_TIER VALUES
(1,'Bronze',0,0.02),
(2,'Silver',200,0.05),
(3,'Gold',500,0.10),
(4,'Platinum',1000,0.15),
(5,'Diamond',2000,0.20),
(6,'VIP',5000,0.25),
(7,'Elite',8000,0.30),
(8,'Royal',12000,0.35),
(9,'Premium',15000,0.40),
(10,'Ultimate',20000,0.50);

-- =========================
-- 4. INGREDIENT_CATALOG
-- =========================
INSERT INTO INGREDIENT_CATALOG VALUES
(1,'Chicken','kg',5,'Meat',200),
(2,'Beef','kg',5,'Meat',250),
(3,'Mutton','kg',3,'Meat',400),
(4,'Rice','kg',10,'Grain',50),
(5,'Flour','kg',8,'Grain',30),
(6,'Yogurt','litre',5,'Dairy',40),
(7,'Butter','kg',2,'Dairy',100),
(8,'Green Chili','g',300,'Vegetable',10),
(9,'Tomato','kg',6,'Vegetable',20),
(10,'Spices','g',500,'Spice',25);

-- =========================
-- 5. SUPPLIER
-- =========================
INSERT INTO SUPPLIER VALUES
(1,'Al Madina Meat','Hassan','03210000001'),
(2,'Karachi Meat Hub','Bilal','03210000002'),
(3,'Punjab Grains','Ahmed','03210000003'),
(4,'Fresh Farms','Usman','03210000004'),
(5,'Dairy Best','Saad','03210000005'),
(6,'Green Valley','Zain','03210000006'),
(7,'Spice Bazaar','Imran','03210000007'),
(8,'Sabzi Mandi','Ali','03210000008'),
(9,'Quality Foods','Hamza','03210000009'),
(10,'Prime Supplies','Farhan','03210000010');

-- =========================
-- 6. CAMPAIGN
-- =========================
INSERT INTO CAMPAIGN VALUES
(1,'Ramadan Deal',2.0,'2026-03-30'),
(2,'Eid Offer',1.5,'2026-04-15'),
(3,'Weekend Deal',1.2,'2026-06-30'),
(4,'Summer Feast',1.3,'2026-08-01'),
(5,'Winter Deal',1.4,'2026-12-01'),
(6,'Student Discount',1.1,'2026-07-01'),
(7,'Family Deal',1.6,'2026-09-01'),
(8,'New Year',2.5,'2026-01-05'),
(9,'Independence',1.7,'2026-08-14'),
(10,'Flash Sale',1.8,'2026-05-30');

-- =========================
-- 7. MENU_ITEM
-- =========================
INSERT INTO MENU_ITEM VALUES
(1,'Chicken Biryani',450,5),
(2,'Beef Biryani',500,5),
(3,'Mutton Karahi',1200,5),
(4,'Chicken Karahi',900,4),
(5,'Chicken Handi',850,4),
(6,'Nihari',600,5),
(7,'Haleem',350,4),
(8,'Seekh Kabab',400,5),
(9,'Paratha Roll',250,4),
(10,'Kheer',200,5);

-- =========================
-- 8. STAFF (24)
-- =========================
INSERT INTO STAFF VALUES
(1,1,1,'b1_admin1','scrypt:32768:8:1$XngJG1GLZLg9yEjb$a9f08f4e6434e46ff980a03e6263756af008dd866f039d1de6dd8e32740e42445e46e110d4817deb62db4fde91aca0ffe84cb72e0e15ede3dd6acd795e343b07','Saad'),
(2,1,2,'b1_admin2','scrypt:32768:8:1$wDwG5BpbZTHqPFB8$d9af6eee20f18631c2d58ac48bb404ba6263c3f680fb8966f96be7a941f46ccee40a9d6cbddd7334696e93bf77e1108fdcb3c3db055e64cd27690b39d8d0ba6f','Ahmed'),
(3,1,5,'b1_w1','scrypt:32768:8:1$JOKp8CIHmT3HZxCE$88ea325694b722b323806f9e2eb3ec79c76aa21a4002e665e739cc79249f383ad2342768681b729bf66fc1cc060f502ae5ef95ef479b68a4490abd17ad7279bc','Usman'),
(4,1,5,'b1_w2','scrypt:32768:8:1$VpC5wSDsqGYzP2k9$9a57d0338f30761d9407fbe7b075662791c2e4f4c129d85ebb1bd64cf38fb5fc0f648a13c0ffe05c4cf97e49a03057b5185086f58fe281ccd03f36bc1e19cc2d','Bilal'),
(5,1,5,'b1_w3','scrypt:32768:8:1$rjb6ZonxbwfbU0md$ab99dfe5107612e1036cefd89c8c6ef1098c2948484c26389815bfce737233d0dc5723b3af841012cf6c5597f1b7121ca7b904b4a0e916adca3cbec99af07d71','Hassan'),
(6,1,5,'b1_w4','scrypt:32768:8:1$F1YG1Oa4ko4lihco$8a88100e0c66e19adf0a502b386552a794a4e7c66cddbc54692e100c04874f7a418b363bbdcdc542a39257605513dc172112916e4752d22134da3eb29b6cbf3f','Zain'),
(7,1,5,'b1_w5','scrypt:32768:8:1$9pRGC1Wx619XYDwL$27d57f00de9a4c07667d00772c63145a645934d0a4847b2ade551927c58a5c8fa6a183b849f0022a26e424ee5e0fcbd055e1c131d1a045b691c251b7fb9faa86','Saad'),

(8,2,1,'b2_admin1','scrypt:32768:8:1$RQuIqHeaquOc8om4$82cedf46684591996106718aec4881cccb8019274d2e0ba574a6fdf8d5dcd266aa252ea4e5e7685af50f7f0cf3b2fc1a437581703a60c67aad66dc19e2bdf48e','Hamza'),
(9,2,2,'b2_admin2','scrypt:32768:8:1$ein7t50HTWwNHqPJ$5f9f7cc7ed92ba6c7cbf5fe048fa5fa0d18afa114b3ae4a8e6dadadff9eb8b846637ba13a884cec9610c1c7238c867406eb0929e411056855d025049abd83710','Farhan'),
(10,2,5,'b2_w1','scrypt:32768:8:1$1OJJtrCOfWt201Sc$6eb7154d3aa622d1cb266279419080775b21348acbac715b45207934839ce815a161bc7f4449aa600aa9cdd8cd3ff8acfe9dec525ce7f5ceea9ca10ff5189404','Adeel'),
(11,2,5,'b2_w2','scrypt:32768:8:1$o42x4832FimMo04p$a440bb71e2439d5069ed0ba020fc5c9c9a6d987e50520118e3d8003d744b5172fdde7a34849d8da8cf3eed3e1c9f3280181fe09fc6a47b244b202eb43a1b7d2a','Raza'),
(12,2,5,'b2_w3','scrypt:32768:8:1$Hk6bCvOjUht7Nzqn$7dd75b935109115d9b67324e44d14ebb27620b3a84c03bed4cff733643a7aa19462fc3eb682cb48b6ce3c07b02d7d25abd86fcd16680cd072d5f956578dad8c4','Imran'),
(13,2,5,'b2_w4','scrypt:32768:8:1$mH3gFG6e5puPu9iR$8486ddc739091b9a14d88aa5557225fbdf7166b9d7f1c3320e78fbc6bab1d2615ae6b85a9bc7aff32ca859ebd7b713bf051d77b7267c72b257a29b75c494bf8b','Junaid'),
(14,2,5,'b2_w5','scrypt:32768:8:1$dTDstC7wgSNBaUwl$5bf6228ab9d6bb8d74800bb4f2c19402c87c5e43b5e5509991d7a3987bf3f87290a004361eede581ed9f25c9a0da62f1b602b8e260934ef6358c491d0368a888','Kashif'),

(15,3,1,'b3_admin1','scrypt:32768:8:1$DID5p18mhoDJBwZZ$3b1cba563d73f2209c68f6e6dc5f939f583ee4f6536f56684c99b57cd7b93cfb7986026412f7e66427d67b7d45ba00d545bb58e3a3763e52d9f418a2eaa76682','Tariq'),
(16,3,2,'b3_admin2','scrypt:32768:8:1$D6OYUC9GDxNaCl9B$ce463888ca3555797263e1e35afd075973a8f3ba0d7c4cbbebe5f0b7dd7ea88d834bdafed55d20b7883a1d097bd87b06f52872a2ed8f0b74f799a117dcea918a','Noman'),
(17,3,5,'b3_w1','scrypt:32768:8:1$8uMPBWmLX1ttm6Kl$cb97e174e42ad5ff9ce23bfcc5aa34e4b262a814ba45d0402d97187cf797fa86d8e10914759e0e14f510cdd46aded9606619e673b80e4af31d127666811f58c1','Shahid'),
(18,3,5,'b3_w2','scrypt:32768:8:1$ZKeqp0l6zcWtQqhT$ac69f780aa88539ceafa9184dd7b520707ff76e565bb076a8340674899fca296e24b42a820b9db31f7a766bd81ea1b98a85625fa967430e39b847fa5754f4347','Adnan'),
(19,3,5,'b3_w3','scrypt:32768:8:1$9GYZ4gArQWwdp5QJ$861a0de7c4541333c53363a1f32654ce5eb99b278c5d67b073d78f6fb68e7fd443f1d0d6d887d60852384be0cf17db40ac258a40bf7a5b32a81de4779a557cd6','Waqas'),
(20,3,5,'b3_w4','scrypt:32768:8:1$acmtgm7ydEI8q2fk$199094dd7889eabfce1173a187bf733112989d3a2c6390e01ec2cfca2cce3d76442d61555074b97683542a64133f47aed42e76b668917d802a397ba9eba1bd7c','Asif'),
(21,3,5,'b3_w5','scrypt:32768:8:1$bMiewuzrTQpVN0Jj$3bf3a362892c2b9230780e01e2fb1def9f546c4ac52d3f9ddf6f698dfe2bff6c21210ab32748f27d85e02c8f3e56c00f635c290519c775b5dcfde4a0ba710e89','Sajid'),

(22,1,3,'b1_chef','scrypt:32768:8:1$mDxV6GhU5wlHF0gL$c79aa72a49062a2c707660d967683fd8d3921fe437c7f5625a6c852b9dc6522c21c10b149452e233e5ef65e52ef062ca17352034509cafd2f1ec31600f72062c','Kamran'),
(23,2,3,'b2_chef','scrypt:32768:8:1$P3olAuzZAA4ddDfA$37a92e10f3c3011624f87c53b195c7589e004086e3abf862b1ea9004ec1e38a689e20c6e9346d6d209e2452c53c0ba039a8cba4c233931ef285454f87624226c','Rashid'),
(24,3,3,'b3_chef','scrypt:32768:8:1$9CtYiQm79vMOaDVk$d04242da935c871578cfcf6fbe10a19f22bfffb761188db511d1ed74d81c682a889dfc9fc58369a08a0154f79bc1cee42b73600fcab009959934bffe4b16ab16','Nadeem');

-- =========================
-- 9. CUSTOMER
-- =========================
INSERT INTO CUSTOMER VALUES
(1,1,'Ali Khan','03011111111',100),
(2,2,'Sara Malik','03022222222',300),
(3,3,'Ahmed Raza','03033333333',600),
(4,4,'Fatima Noor','03044444444',1200),
(5,5,'Usman Tariq','03055555555',2500),
(6,6,'Hassan Ali','03066666666',6000),
(7,7,'Ayesha Khan','03077777777',9000),
(8,8,'Bilal Ahmed','03088888888',13000),
(9,9,'Zain Malik','03099999999',16000),
(10,10,'Hamza Khan','03100000000',21000);

-- =========================
-- 10. DINING_TABLE (10 + Virtual per branch)
-- =========================
INSERT INTO DINING_TABLE VALUES
-- Branch 1
(1,1,1,4,'Available'),(2,1,2,4,'Occupied'),(3,1,3,6,'Reserved'),
(4,1,4,2,'Available'),(5,1,5,4,'Available'),(6,1,6,6,'Occupied'),
(7,1,7,2,'Reserved'),(8,1,8,8,'Available'),(9,1,9,4,'Available'),
(10,1,10,6,'Occupied'),(11,1,0,0,'Virtual'),

-- Branch 2
(12,2,1,4,'Available'),(13,2,2,4,'Occupied'),(14,2,3,6,'Reserved'),
(15,2,4,2,'Available'),(16,2,5,4,'Available'),(17,2,6,6,'Occupied'),
(18,2,7,2,'Reserved'),(19,2,8,8,'Available'),(20,2,9,4,'Available'),
(21,2,10,6,'Occupied'),(22,2,0,0,'Virtual'),

-- Branch 3
(23,3,1,4,'Available'),(24,3,2,4,'Occupied'),(25,3,3,6,'Reserved'),
(26,3,4,2,'Available'),(27,3,5,4,'Available'),(28,3,6,6,'Occupied'),
(29,3,7,2,'Reserved'),(30,3,8,8,'Available'),(31,3,9,4,'Available'),
(32,3,10,6,'Occupied'),(33,3,0,0,'Virtual');

-- =========================
-- 11. FURNITURE
-- =========================
INSERT INTO FURNITURE VALUES
(1,1,'Chair'),(2,1,'Table'),(3,1,'Sofa'),
(4,2,'Chair'),(5,2,'Table'),(6,2,'Sofa'),
(7,3,'Chair'),(8,3,'Table'),(9,3,'Sofa'),
(10,1,'Table');

-- =========================
-- 12. BRANCH_INVENTORY
-- =========================
INSERT INTO BRANCH_INVENTORY VALUES
(1,1,'OK','2026-05-01'),
(2,2,'OK','2026-05-01'),
(3,3,'OK','2026-05-01');

-- =========================
-- 13. INVENTORY_ITEM
-- =========================
INSERT INTO INVENTORY_ITEM VALUES
(1,1,1,20),(1,2,2,15),(1,3,3,10),
(2,4,4,50),(2,5,5,40),(2,6,6,25),
(3,7,7,12),(3,8,8,8),(3,9,9,30),(3,10,10,60);

-- =========================
-- 14. RECIPE
-- =========================
INSERT INTO RECIPE VALUES
(1,1,1,0.5),(2,1,4,0.3),
(3,2,2,0.5),(4,3,3,0.7),
(5,4,1,0.6),(6,5,1,0.5),
(7,6,2,0.4),(8,7,4,0.3),
(9,8,2,0.2),(10,10,6,0.2);

-- =========================
-- 15. RESERVATION
-- =========================
INSERT INTO RESERVATION VALUES
(1,1,1,'2026-05-02','19:00:00',4),
(2,2,12,'2026-05-02','20:00:00',6),
(3,3,23,'2026-05-03','18:30:00',2),
(4,4,2,'2026-05-03','21:00:00',6),
(5,5,13,'2026-05-04','19:30:00',2),
(6,6,24,'2026-05-04','20:30:00',4),
(7,7,3,'2026-05-05','18:00:00',6),
(8,8,14,'2026-05-05','21:30:00',2),
(9,9,25,'2026-05-06','19:00:00',6),
(10,10,33,'2026-05-06','20:00:00',4);

-- =========================
-- 16. ORDER
-- =========================
INSERT INTO `ORDER` VALUES
(1,1,3,1,1,'2026-05-02 19:10:00','Completed','Dine-In',900),
(2,12,4,1,NULL,'2026-05-02 20:10:00','Completed','Dine-In',1200),
(3,11,5,1,2,'2026-05-02 21:00:00','Completed','Takeaway',850),
(4,22,6,2,1,'2026-05-03 18:40:00','Completed','Takeaway',600),
(5,33,7,3,NULL,'2026-05-03 19:20:00','Completed','Delivery',700),
(6,23,8,3,3,'2026-05-04 20:00:00','Completed','Dine-In',950),
(7,1,9,1,NULL,'2026-05-05 19:00:00','Completed','Dine-In',500),
(8,12,10,2,4,'2026-05-05 20:40:00','Completed','Dine-In',1100),
(9,23,11,3,NULL,'2026-05-06 21:00:00','Completed','Dine-In',650),
(10,33,12,3,NULL,'2026-05-06 21:30:00','Completed','Dine-In',800);

-- =========================
-- 17. ORDER_ITEM
-- =========================
INSERT INTO ORDER_ITEM VALUES
(1,1,1,2,450),(2,2,3,1,1200),(3,3,5,1,850),
(4,4,6,1,600),(5,5,8,1,400),(6,6,4,1,900),
(7,7,7,1,350),(8,8,2,1,500),(9,9,3,1,1200),(10,10,6,1,600);

-- =========================
-- 18. MENU_INGREDIENT_SUBSTITUTION
-- =========================

INSERT INTO MENU_INGREDIENT_SUBSTITUTION VALUES
(1,1,1,2,100),(2,2,2,3,150),(3,3,3,1,120),
(4,4,1,2,80),(5,5,1,3,200),
(6,6,2,1,90),(7,7,4,5,50),
(8,8,2,3,100),(9,9,5,4,40),(10,10,6,7,60);

-- =========================
-- 19. ORDER_ITEM_MODIFICATION
-- =========================
INSERT INTO ORDER_ITEM_MODIFICATION VALUES
(1,1,NULL,8,1,10),(2,2,9,NULL,1,0),
(3,3,NULL,7,1,20),(4,4,8,NULL,1,0),
(5,5,NULL,9,1,15),(6,6,NULL,10,1,25),
(7,7,7,NULL,1,0),(8,8,NULL,6,1,30),
(9,9,NULL,8,1,10),(10,10,9,NULL,1,0);

-- =========================
-- 20. PAYMENT
-- =========================
INSERT INTO PAYMENT VALUES
(1,1,1,'Cash',900,50,850,'2026-05-02 19:30:00'),
(2,2,2,'Card',1200,100,1100,'2026-05-02 20:30:00'),
(3,3,3,'Cash',850,0,850,'2026-05-02 21:10:00'),
(4,4,4,'Card',600,50,550,'2026-05-03 19:00:00'),
(5,5,5,'Cash',700,0,700,'2026-05-03 19:50:00'),
(6,6,6,'Card',950,100,850,'2026-05-04 20:30:00'),
(7,7,7,'Cash',500,0,500,'2026-05-05 19:20:00'),
(8,8,8,'Card',1100,100,1000,'2026-05-05 21:00:00'),
(9,9,9,'Cash',650,50,600,'2026-05-06 21:10:00'),
(10,10,10,'Card',800,0,800,'2026-05-06 21:40:00');

COMMIT;

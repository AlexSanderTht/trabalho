-- --------------------------------------------------------
-- Servidor:                     master/devel
-- Versão do servidor:           10.5.9-MariaDB - mariadb.org binary distribution
-- OS do Servidor:               Win64
-- HeidiSQL Versão:              12.8.0.6908
-- --------------------------------------------------------

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET NAMES utf8 */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

-- Copiando estrutura para tabela db_a1pro_2.tb_info_sistema
CREATE TABLE IF NOT EXISTS `tb_info_sistema` (
  `tb_inf_sis_id` int(11) NOT NULL AUTO_INCREMENT,
  `tb_inf_sis_sistema` enum('F + N','F + N + T','2F','2F + T','2F + N','2F + N + T','3F','3F + T','3F + N','3F + N + T','3F + SH','2P') NOT NULL,
  `tb_inf_sis_formacao` enum('UNIPOLAR','BIPOLAR','TRIPOLAR','TETRAPOLAR','PENTAPOLAR') DEFAULT NULL,
  `tb_inf_sis_quant_vias` enum('2','3','4','5') NOT NULL,
  `tb_inf_sis_nivel_tensao` enum('BT','MT') NOT NULL,
  `tb_inf_sis_fase_tipo` enum('MONOFASICO','BIFASICO','TRIFASICO','N/A') NOT NULL,
  `tb_inf_sis_corrente_tipo` enum('CA','CC') NOT NULL,
  `tb_inf_sis_terra` tinyint(1) NOT NULL,
  `tb_inf_sis_neutro` tinyint(1) NOT NULL,
  PRIMARY KEY (`tb_inf_sis_id`)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=latin1;

-- Copiando dados para a tabela db_a1pro_2.tb_info_sistema: ~15 rows (aproximadamente)
INSERT INTO `tb_info_sistema` (`tb_inf_sis_id`, `tb_inf_sis_sistema`, `tb_inf_sis_formacao`, `tb_inf_sis_quant_vias`, `tb_inf_sis_nivel_tensao`, `tb_inf_sis_fase_tipo`, `tb_inf_sis_corrente_tipo`, `tb_inf_sis_terra`, `tb_inf_sis_neutro`) VALUES
	(1, 'F + N', 'BIPOLAR', '2', 'BT', 'MONOFASICO', 'CA', 0, 1),
	(2, 'F + N + T', 'TRIPOLAR', '3', 'BT', 'MONOFASICO', 'CA', 1, 1),
	(3, '2F', 'BIPOLAR', '2', 'BT', 'BIFASICO', 'CA', 0, 0),
	(4, '2F + T', 'TRIPOLAR', '3', 'BT', 'BIFASICO', 'CA', 1, 0),
	(5, '2F + N', 'TRIPOLAR', '3', 'BT', 'BIFASICO', 'CA', 0, 1),
	(6, '2F + N + T', 'TETRAPOLAR', '4', 'BT', 'BIFASICO', 'CA', 1, 1),
	(7, '3F', 'TRIPOLAR', '3', 'BT', 'TRIFASICO', 'CA', 0, 0),
	(8, '3F', 'TRIPOLAR', '3', 'MT', 'TRIFASICO', 'CA', 0, 0),
	(9, '3F + T', 'TETRAPOLAR', '4', 'BT', 'TRIFASICO', 'CA', 1, 0),
	(10, '3F + T', 'TETRAPOLAR', '4', 'MT', 'TRIFASICO', 'CA', 1, 0),
	(11, '3F + N', 'TETRAPOLAR', '4', 'BT', 'TRIFASICO', 'CA', 0, 1),
	(12, '3F + N', 'TETRAPOLAR', '4', 'MT', 'TRIFASICO', 'CA', 0, 1),
	(13, '3F + N + T', 'TETRAPOLAR', '4', 'BT', 'TRIFASICO', 'CA', 1, 1),
	(14, '3F + SH', 'TRIPOLAR', '3', 'MT', 'TRIFASICO', 'CA', 0, 0),
	(15, '2P', 'BIPOLAR', '2', 'BT', 'N/A', 'CC', 0, 0);

/*!40103 SET TIME_ZONE=IFNULL(@OLD_TIME_ZONE, 'system') */;
/*!40101 SET SQL_MODE=IFNULL(@OLD_SQL_MODE, '') */;
/*!40014 SET FOREIGN_KEY_CHECKS=IFNULL(@OLD_FOREIGN_KEY_CHECKS, 1) */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40111 SET SQL_NOTES=IFNULL(@OLD_SQL_NOTES, 1) */;
